import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from dao.bank_dao import BankDAO
from forms.utils import fmt
from forms.word_export import export_report


class UserDepositsForm(ttk.Frame):
    def __init__(self, notebook, user):
        super().__init__(notebook)
        notebook.add(self, text='Мои вклады')
        self.user = user
        self.client_map = {}
        self.type_map = {}
        self.branch_map = {}
        self.current_headers = []
        self.current_data = []
        self.current_summary = ''
        self._build()
        self.load_filters()
        self.load_deposits()

    def _build(self):
        ttk.Label(
            self,
            text='Клиентский режим: оформление и просмотр вкладов',
            font=('Arial', 16, 'bold')
        ).pack(anchor='w', padx=10, pady=(10, 5))

        ttk.Label(
            self,
            text='Пользователь может только оформить вклад, посмотреть вклады выбранного клиента и сформировать отчет по ним.',
            foreground='blue'
        ).pack(anchor='w', padx=10, pady=(0, 10))

        form = ttk.LabelFrame(self, text='Оформление вклада', padding=10)
        form.pack(fill='x', padx=10, pady=10)

        ttk.Label(form, text='Клиент:').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.client_combo = ttk.Combobox(form, state='readonly', width=35)
        self.client_combo.grid(row=0, column=1, padx=5, pady=5)
        self.client_combo.bind('<<ComboboxSelected>>', lambda event: self.load_deposits())

        ttk.Label(form, text='Тип вклада:').grid(row=0, column=2, padx=5, pady=5, sticky='w')
        self.type_combo = ttk.Combobox(form, state='readonly', width=30)
        self.type_combo.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text='Филиал:').grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.branch_combo = ttk.Combobox(form, state='readonly', width=35)
        self.branch_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form, text='Сумма:').grid(row=1, column=2, padx=5, pady=5, sticky='w')
        self.amount_entry = ttk.Entry(form, width=33)
        self.amount_entry.grid(row=1, column=3, padx=5, pady=5)

        buttons = ttk.Frame(form)
        buttons.grid(row=2, column=0, columnspan=4, pady=10)
        ttk.Button(buttons, text='Оформить вклад', command=self.create_deposit).pack(side='left', padx=5)
        ttk.Button(buttons, text='Показать мои вклады', command=self.load_deposits).pack(side='left', padx=5)
        ttk.Button(buttons, text='Сформировать отчет', command=self.make_report).pack(side='left', padx=5)
        ttk.Button(buttons, text='Экспорт отчета в Word', command=self.export_word).pack(side='left', padx=5)

        self.status = ttk.Label(form, text='', foreground='green')
        self.status.grid(row=3, column=0, columnspan=4)

        table_frame = ttk.LabelFrame(self, text='Вклады выбранного клиента', padding=5)
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('Клиент', 'Тип вклада', 'Филиал', 'Сумма', 'Дата открытия', 'Статус')
        widths = [220, 180, 160, 120, 130, 120]
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=18)
        for col, width in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)

        scroll = ttk.Scrollbar(table_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

        self.summary = ttk.Label(self, text='', font=('Arial', 11, 'bold'))
        self.summary.pack(fill='x', padx=10, pady=(0, 10))

    def load_filters(self):
        clients = BankDAO.get_clients()
        self.client_map.clear()
        labels = []
        for row in clients:
            label = str(row.full_name)
            labels.append(label)
            self.client_map[label] = row.client_id
        self.client_combo['values'] = labels
        if labels and not self.client_combo.get():
            self.client_combo.set(labels[0])

        deposit_types = BankDAO.get_deposit_types()
        self.type_map.clear()
        labels = []
        for row in deposit_types:
            label = str(row.type_name)
            labels.append(label)
            self.type_map[label] = row.type_id
        self.type_combo['values'] = labels
        if labels and not self.type_combo.get():
            self.type_combo.set(labels[0])

        branches = BankDAO.get_branches()
        self.branch_map.clear()
        labels = []
        for row in branches:
            label = str(row.city)
            labels.append(label)
            self.branch_map[label] = row.branch_id
        self.branch_combo['values'] = labels
        if labels and not self.branch_combo.get():
            self.branch_combo.set(labels[0])

    def get_selected_client_id(self):
        return self.client_map.get(self.client_combo.get())

    def create_deposit(self):
        client_id = self.get_selected_client_id()
        type_id = self.type_map.get(self.type_combo.get())
        branch_id = self.branch_map.get(self.branch_combo.get())

        if not client_id:
            messagebox.showwarning('Ошибка', 'Выберите клиента')
            return
        if not type_id:
            messagebox.showwarning('Ошибка', 'Выберите тип вклада')
            return
        if not branch_id:
            messagebox.showwarning('Ошибка', 'Выберите филиал')
            return

        try:
            amount = float(self.amount_entry.get().strip().replace(',', '.'))
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning('Ошибка', 'Введите положительную сумму вклада')
            return

        try:
            BankDAO.create_user_deposit(client_id, type_id, branch_id, amount)
            self.amount_entry.delete(0, tk.END)
            self.status.config(text='Вклад успешно оформлен', foreground='green')
            self.load_deposits()
        except Exception as e:
            messagebox.showerror('Ошибка оформления вклада', str(e))

    def load_deposits(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        client_id = self.get_selected_client_id()
        if not client_id:
            self.summary.config(text='Выберите клиента')
            return

        try:
            rows = BankDAO.get_client_deposits(client_id)
            total = 0
            active_count = 0
            data = []
            for row in rows:
                amount = float(row.amount or 0)
                total += amount
                if row.status == 'active':
                    active_count += 1
                row_data = (row.ClientName, row.type_name, row.city, f'{amount:.2f}', fmt(row.open_date), row.status)
                data.append(row_data)
                self.tree.insert('', 'end', values=row_data)

            self.current_headers = ['Клиент', 'Тип вклада', 'Филиал', 'Сумма', 'Дата открытия', 'Статус']
            self.current_data = data
            self.current_summary = f'Всего вкладов: {len(rows)} | Активных: {active_count} | Общая сумма: {total:.2f}'
            self.summary.config(text=self.current_summary)
        except Exception as e:
            messagebox.showerror('Ошибка загрузки вкладов', str(e))

    def make_report(self):
        self.load_deposits()
        messagebox.showinfo('Отчет', 'Отчет по вкладам выбранного клиента сформирован в таблице')

    def export_word(self):
        if not self.current_data:
            messagebox.showwarning('Ошибка', 'Сначала сформируйте отчет или выберите клиента с вкладами')
            return

        filename = filedialog.asksaveasfilename(
            defaultextension='.docx',
            filetypes=[('Word document', '*.docx')],
            title='Сохранить отчет по вкладам'
        )
        if not filename:
            return

        try:
            export_report(
                filename,
                f'Отчет по вкладам клиента: {self.client_combo.get()}',
                self.current_headers,
                self.current_data,
                self.current_summary
            )
            messagebox.showinfo('Успех', 'Отчет сохранен в Word')
        except Exception as e:
            messagebox.showerror('Ошибка экспорта', str(e))
