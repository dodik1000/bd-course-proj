import tkinter as tk
from tkinter import ttk, messagebox

from dao.bank_dao import BankDAO
from forms.utils import fmt


class TableForm(ttk.Frame):
    def __init__(self, notebook, title, table_key, columns, fields, insert_sql, update_sql, delete_sql, id_attr,
                 allow_add=True, allow_update=True, allow_delete=True):
        super().__init__(notebook)
        notebook.add(self, text=title)

        self.title = title
        self.table_key = table_key
        self.columns = columns
        self.fields = fields
        self.insert_sql = insert_sql
        self.update_sql = update_sql
        self.delete_sql = delete_sql
        self.id_attr = id_attr
        self.allow_add = allow_add
        self.allow_update = allow_update
        self.allow_delete = allow_delete

        self.rows = []
        self.selected_id = None
        self.entries = {}
        self.combo_maps = {}
        self.display_columns = []
        self.column_attrs = []

        self._prepare_columns()
        self._build()
        self.load_data()

    def _prepare_columns(self):
        self.display_columns.clear()
        self.column_attrs.clear()

        for col in self.columns:
            if len(col) == 3:
                if isinstance(col[1], int):
                    display_name = col[0]
                    width = col[1]
                    attr = col[2]
                else:
                    attr = col[0]
                    display_name = col[1]
                    width = col[2]
            elif len(col) == 2:
                display_name = col[0]
                width = col[1]
                attr = None
            else:
                raise ValueError('Неверный формат columns')

            self.display_columns.append((display_name, width))
            self.column_attrs.append(attr)

    def _build(self):
        form = ttk.LabelFrame(self, text='Данные записи', padding=10)
        form.pack(fill='x', padx=10, pady=10)

        for i, field in enumerate(self.fields):
            ttk.Label(form, text=field['label'] + ':').grid(
                row=i // 4,
                column=(i % 4) * 2,
                padx=5,
                pady=5,
                sticky='w'
            )

            if field.get('type') == 'combo':
                widget = ttk.Combobox(form, width=25, state='readonly')
            else:
                widget = ttk.Entry(form, width=28)

            widget.grid(row=i // 4, column=(i % 4) * 2 + 1, padx=5, pady=5)
            self.entries[field['name']] = widget

        buttons_row = (len(self.fields) + 3) // 4 + 1
        btns = ttk.Frame(form)
        btns.grid(row=buttons_row, column=0, columnspan=8, pady=10)

        if self.allow_add:
            ttk.Button(btns, text='Добавить', command=self.add_record).pack(side='left', padx=5)
        if self.allow_update:
            ttk.Button(btns, text='Изменить', command=self.update_record).pack(side='left', padx=5)
        if self.allow_delete:
            ttk.Button(btns, text='Удалить', command=self.delete_record).pack(side='left', padx=5)

        ttk.Button(btns, text='Очистить', command=self.clear_form).pack(side='left', padx=5)
        ttk.Button(btns, text='Обновить', command=self.load_data).pack(side='left', padx=5)

        self.status = ttk.Label(form, text='', foreground='green')
        self.status.grid(row=buttons_row + 1, column=0, columnspan=8)

        table_frame = ttk.LabelFrame(self, text=f'Список: {self.title}', padding=5)
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)

        tree_columns = [display_name for display_name, width in self.display_columns]
        self.tree = ttk.Treeview(table_frame, columns=tree_columns, show='headings', height=15)

        for display_name, width in self.display_columns:
            self.tree.heading(display_name, text=display_name)
            self.tree.column(display_name, width=width)

        scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def reload_combos(self):
        for field in self.fields:
            if field.get('type') != 'combo':
                continue

            rows = field['loader']()
            labels = []
            mapping = {}

            for row in rows:
                key = row[0]
                label = str(row[1])
                labels.append(label)
                mapping[label] = key

            self.combo_maps[field['name']] = mapping
            self.entries[field['name']]['values'] = labels

    def load_data(self):
        self.reload_combos()

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.rows = BankDAO.get_table_data(self.table_key)

        for row in self.rows:
            values = []

            for attr in self.column_attrs:
                if attr and hasattr(row, attr):
                    values.append(fmt(getattr(row, attr)))

            if not values:
                values = [fmt(value) for value in list(row)[1:]]

            self.tree.insert('', 'end', values=values)

        self.status.config(text=f'Загружено записей: {len(self.rows)}', foreground='green')

    def get_form_values(self):
        result = []

        for field in self.fields:
            raw = self.entries[field['name']].get().strip()

            if field.get('required') and not raw:
                raise ValueError(f"Заполните поле: {field['label']}")

            if field.get('type') == 'float':
                result.append(float(raw.replace(',', '.')))
            elif field.get('type') == 'int':
                result.append(int(raw))
            elif field.get('type') == 'combo':
                if not raw:
                    result.append(None)
                else:
                    result.append(self.combo_maps[field['name']][raw])
            else:
                result.append(raw if raw else None)

        return result

    def add_record(self):
        if not self.allow_add:
            messagebox.showwarning('Доступ запрещен', 'У вашей роли нет права добавлять записи')
            return

        try:
            values = self.get_form_values()
            BankDAO.execute(self.insert_sql, values)
            self.clear_form()
            self.load_data()
            self.status.config(text='Запись добавлена', foreground='green')
        except Exception as e:
            messagebox.showerror('Ошибка добавления', str(e))

    def update_record(self):
        if not self.allow_update:
            messagebox.showwarning('Доступ запрещен', 'У вашей роли нет права изменять записи')
            return

        if not self.selected_id:
            messagebox.showwarning('Ошибка', 'Выберите запись')
            return

        try:
            values = self.get_form_values()
            values.append(self.selected_id)
            BankDAO.execute(self.update_sql, values)
            self.clear_form()
            self.load_data()
            self.status.config(text='Запись изменена', foreground='green')
        except Exception as e:
            messagebox.showerror('Ошибка изменения', str(e))

    def delete_record(self):
        if not self.allow_delete:
            messagebox.showwarning('Доступ запрещен', 'У вашей роли нет права удалять записи')
            return

        if not self.selected_id:
            messagebox.showwarning('Ошибка', 'Выберите запись')
            return

        if not messagebox.askyesno('Подтверждение', 'Удалить выбранную запись?'):
            return

        try:
            BankDAO.execute(self.delete_sql, [self.selected_id])
            self.clear_form()
            self.load_data()
            self.status.config(text='Запись удалена', foreground='green')
        except Exception as e:
            messagebox.showerror('Ошибка удаления', str(e))

    def clear_form(self):
        self.selected_id = None

        for widget in self.entries.values():
            if isinstance(widget, ttk.Combobox):
                widget.set('')
            else:
                widget.delete(0, tk.END)

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        index = self.tree.index(selected[0])
        row = self.rows[index]
        self.selected_id = getattr(row, self.id_attr)

        for field in self.fields:
            widget = self.entries[field['name']]

            if isinstance(widget, ttk.Combobox):
                display_attr = field.get('display_attr')
                if display_attr and hasattr(row, display_attr):
                    widget.set(str(getattr(row, display_attr)))
                else:
                    widget.set('')
            else:
                widget.delete(0, tk.END)
                source_attr = field.get('source_attr')
                if source_attr and hasattr(row, source_attr):
                    value = getattr(row, source_attr)
                    if value is not None:
                        widget.insert(0, fmt(value))
