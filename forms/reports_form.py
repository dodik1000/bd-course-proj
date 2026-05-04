import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from dao.bank_dao import BankDAO
from forms.utils import fmt, sql_date_from_ru
from forms.word_export import export_report


class ReportsForm(ttk.Frame):
    def __init__(self, notebook, role='user'):
        super().__init__(notebook)
        notebook.add(self, text='Итоги и отчеты')
        self.role = role
        self.rows = []
        self.branch_map = {}
        self.client_map = {}
        self.current_report_title = ''
        self.current_headers = []
        self.current_data = []
        self._build()
        self.load_filters()

    def _build(self):
        params = ttk.LabelFrame(self, text='Параметры формирования итогов', padding=10)
        params.pack(fill='x', padx=10, pady=10)

        ttk.Label(params, text='Дата с:').grid(row=0, column=0, padx=5, pady=5)
        self.date_from = ttk.Entry(params, width=15)
        self.date_from.grid(row=0, column=1, padx=5, pady=5)
        self.date_from.insert(0, '01.01.2026')

        ttk.Label(params, text='Дата по:').grid(row=0, column=2, padx=5, pady=5)
        self.date_to = ttk.Entry(params, width=15)
        self.date_to.grid(row=0, column=3, padx=5, pady=5)
        self.date_to.insert(0, '31.12.2026')

        ttk.Label(params, text='Филиал:').grid(row=0, column=4, padx=5, pady=5)
        self.branch_combo = ttk.Combobox(params, state='readonly', width=25)
        self.branch_combo.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(params, text='Тип операции:').grid(row=0, column=6, padx=5, pady=5)
        self.type_combo = ttk.Combobox(params, state='readonly', width=24)
        self.type_combo.grid(row=0, column=7, padx=5, pady=5)

        ttk.Label(params, text='Клиент:').grid(row=1, column=0, padx=5, pady=5)
        self.client_combo = ttk.Combobox(params, state='readonly', width=30)
        self.client_combo.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky='w')

        ttk.Button(params, text='Детальный отчет', command=self.generate_detail).grid(row=1, column=3, padx=5, pady=10)
        ttk.Button(params, text='Итоги по филиалам', command=self.generate_branch_summary).grid(row=1, column=4, padx=5, pady=10)
        ttk.Button(params, text='Итоги по типам операций', command=self.generate_type_summary).grid(row=1, column=5, padx=5, pady=10)
        ttk.Button(params, text='Итоги по вкладам', command=self.generate_deposits_summary).grid(row=1, column=6, padx=5, pady=10)
        ttk.Button(params, text='Активность клиентов', command=self.generate_clients_activity).grid(row=1, column=7, padx=5, pady=10)

        btns = ttk.Frame(self)
        btns.pack(fill='x', padx=10)
        ttk.Button(btns, text='Экспорт в Word', command=self.export_word).pack(side='left', padx=5)
        ttk.Button(btns, text='Печать', command=self.print_hint).pack(side='left', padx=5)

        self.table_frame = ttk.LabelFrame(self, text='Результат отчета', padding=5)
        self.table_frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.tree = None
        self.summary = ttk.Label(self, text='', font=('Arial', 11, 'bold'))
        self.summary.pack(fill='x', padx=10, pady=5)

        self.create_tree(['Показатель', 'Значение'], [300, 300])

    def create_tree(self, columns, widths):
        if self.tree is not None:
            self.tree.destroy()
        for child in self.table_frame.winfo_children():
            child.destroy()

        self.tree = ttk.Treeview(self.table_frame, columns=columns, show='headings', height=22)
        for c, w in zip(columns, widths):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w)

        scroll = ttk.Scrollbar(self.table_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

    def load_filters(self):
        branches = BankDAO.get_branches()
        labels = ['Все']
        self.branch_map = {'Все': None}
        for r in branches:
            labels.append(r.city)
            self.branch_map[r.city] = r.branch_id
        self.branch_combo['values'] = labels
        self.branch_combo.set('Все')

        operation_types = ['Все'] + BankDAO.get_operation_types()
        self.type_combo['values'] = operation_types
        self.type_combo.set('Все')

        clients = BankDAO.get_clients()
        client_labels = ['Все']
        self.client_map = {'Все': None}
        for r in clients:
            client_labels.append(r.full_name)
            self.client_map[r.full_name] = r.client_id
        self.client_combo['values'] = client_labels
        self.client_combo.set('Все')

    def get_dates(self):
        df = sql_date_from_ru(self.date_from.get()) if self.date_from.get().strip() else None
        dt = sql_date_from_ru(self.date_to.get()) if self.date_to.get().strip() else None
        return df, dt

    def clear_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def set_current_report(self, title, headers, data, summary):
        self.current_report_title = title
        self.current_headers = headers
        self.current_data = data
        self.summary.config(text=summary)

    def generate_detail(self):
        try:
            df, dt = self.get_dates()
            branch_id = self.branch_map.get(self.branch_combo.get())
            op_type = self.type_combo.get()
            client_id = self.client_map.get(self.client_combo.get())

            rows = BankDAO.get_report(df, dt, branch_id, op_type, client_id)
            headers = ['Дата', 'Клиент', 'Сотрудник', 'Филиал', 'Тип операции', 'Сумма', 'Описание']
            widths = [110, 210, 210, 140, 170, 120, 330]
            self.create_tree(headers, widths)
            self.clear_tree()

            total = 0
            paid_count = 0
            data = []
            for r in rows:
                amount = float(r.amount or 0)
                total += amount
                if amount > 0:
                    paid_count += 1
                row_data = (fmt(r.operation_date), r.client_name, r.employee_name, r.city, r.operation_type, f'{amount:.2f}', r.description or '')
                data.append(row_data)
                self.tree.insert('', 'end', values=row_data)

            summary = f'Операций: {len(rows)} | Денежных операций: {paid_count} | Сервисных операций: {len(rows) - paid_count} | Итоговая сумма: {total:.2f}'
            self.set_current_report('Детальный отчет по операциям банка', headers, data, summary)
        except Exception as e:
            messagebox.showerror('Ошибка отчета', str(e))

    def generate_branch_summary(self):
        try:
            df, dt = self.get_dates()
            rows = BankDAO.get_summary_by_branch(df, dt)
            headers = ['Филиал', 'Кол-во операций', 'Итоговая сумма', 'Средняя сумма', 'Открыто вкладов', 'Закрыто вкладов']
            widths = [180, 150, 160, 160, 150, 150]
            self.create_tree(headers, widths)
            self.clear_tree()

            total = 0
            data = []
            for r in rows:
                total_amount = float(r.total_amount or 0)
                total += total_amount
                row_data = (
                    r.city,
                    r.operation_count or 0,
                    f'{total_amount:.2f}',
                    f'{float(r.avg_amount or 0):.2f}',
                    r.opened_count or 0,
                    r.closed_count or 0,
                )
                data.append(row_data)
                self.tree.insert('', 'end', values=row_data)

            summary = f'Филиалов в отчете: {len(rows)} | Общая сумма операций по филиалам: {total:.2f}'
            self.set_current_report('Итоги работы банка по филиалам', headers, data, summary)
        except Exception as e:
            messagebox.showerror('Ошибка отчета', str(e))

    def generate_type_summary(self):
        try:
            df, dt = self.get_dates()
            rows = BankDAO.get_summary_by_type(df, dt)
            headers = ['Тип операции', 'Кол-во операций', 'Итоговая сумма', 'Средняя сумма', 'Минимум', 'Максимум']
            widths = [220, 150, 160, 160, 130, 130]
            self.create_tree(headers, widths)
            self.clear_tree()

            total = 0
            data = []
            for r in rows:
                total_amount = float(r.total_amount or 0)
                total += total_amount
                row_data = (
                    r.operation_type,
                    r.operation_count,
                    f'{total_amount:.2f}',
                    f'{float(r.avg_amount or 0):.2f}',
                    f'{float(r.min_amount or 0):.2f}',
                    f'{float(r.max_amount or 0):.2f}',
                )
                data.append(row_data)
                self.tree.insert('', 'end', values=row_data)

            summary = f'Типов операций: {len(rows)} | Общая сумма: {total:.2f}'
            self.set_current_report('Итоги работы банка по типам операций', headers, data, summary)
        except Exception as e:
            messagebox.showerror('Ошибка отчета', str(e))

    def generate_deposits_summary(self):
        try:
            rows = BankDAO.get_deposits_summary()
            headers = ['Тип вклада', 'Кол-во вкладов', 'Общая сумма', 'Средняя сумма', 'Активных', 'Закрытых', 'Замороженных']
            widths = [220, 140, 160, 160, 120, 120, 140]
            self.create_tree(headers, widths)
            self.clear_tree()

            total = 0
            data = []
            for r in rows:
                total_amount = float(r.total_amount or 0)
                total += total_amount
                row_data = (
                    r.type_name,
                    r.deposits_count or 0,
                    f'{total_amount:.2f}',
                    f'{float(r.avg_amount or 0):.2f}',
                    r.active_count or 0,
                    r.closed_count or 0,
                    r.frozen_count or 0,
                )
                data.append(row_data)
                self.tree.insert('', 'end', values=row_data)

            summary = f'Типов вкладов: {len(rows)} | Общая сумма вкладов: {total:.2f}'
            self.set_current_report('Итоги по вкладам банка', headers, data, summary)
        except Exception as e:
            messagebox.showerror('Ошибка отчета', str(e))

    def generate_clients_activity(self):
        try:
            df, dt = self.get_dates()
            rows = BankDAO.get_clients_activity(df, dt)
            headers = ['Клиент', 'Кол-во операций', 'Сумма операций', 'Последняя операция']
            widths = [260, 160, 160, 160]
            self.create_tree(headers, widths)
            self.clear_tree()

            total = 0
            data = []
            for r in rows:
                total_amount = float(r.total_amount or 0)
                total += total_amount
                row_data = (
                    r.client_name,
                    r.operation_count or 0,
                    f'{total_amount:.2f}',
                    fmt(r.last_operation_date) if r.last_operation_date else '',
                )
                data.append(row_data)
                self.tree.insert('', 'end', values=row_data)

            summary = f'Клиентов в отчете: {len(rows)} | Общая сумма операций клиентов: {total:.2f}'
            self.set_current_report('Активность клиентов банка', headers, data, summary)
        except Exception as e:
            messagebox.showerror('Ошибка отчета', str(e))

    def export_word(self):
        if not self.current_data:
            messagebox.showwarning('Ошибка', 'Сначала сформируйте отчет')
            return

        filename = filedialog.asksaveasfilename(defaultextension='.docx', filetypes=[('Word document', '*.docx')])
        if not filename:
            return

        try:
            export_report(filename, self.current_report_title, self.current_headers, self.current_data, self.summary.cget('text'))
            messagebox.showinfo('Успех', 'Отчет сохранен в Word')
        except Exception as e:
            messagebox.showerror('Ошибка экспорта', str(e))

    def print_hint(self):
        messagebox.showinfo('Печать', 'Сначала экспортируйте отчет в Word, затем распечатайте документ из Microsoft Word.')
