from tkinter import ttk, messagebox
from dao.bank_dao import BankDAO
from forms.utils import fmt


class JournalForm(ttk.Frame):
    def __init__(self, notebook, can_edit=False):
        super().__init__(notebook)
        notebook.add(self, text='Журнал деятельности')
        self.can_edit = can_edit
        self._build()
        self.load_data()

    def _build(self):
        top = ttk.Frame(self)
        top.pack(fill='x', padx=10, pady=10)

        ttk.Label(top, text='Журнал учета деятельности банка', font=('Arial', 16, 'bold')).pack(side='left')
        ttk.Button(top, text='Обновить журнал', command=self.load_data).pack(side='right', padx=5)

        text = 'Администратор может редактировать справочники и журнал на отдельных вкладках без выхода из приложения.'

        info = ttk.Label(self, text=text, foreground='blue')
        info.pack(anchor='w', padx=10)

        table_container = ttk.Frame(self)
        table_container.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('Дата', 'Клиент', 'Сотрудник', 'Филиал', 'Тип операции', 'Сумма', 'Описание')

        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show='headings'
        )

        widths = [120, 220, 220, 150, 170, 130, 350]

        for c, w in zip(columns, widths):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w)

        scroll = ttk.Scrollbar(table_container, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

        self.summary = ttk.Label(self, text='', font=('Arial', 11, 'bold'))
        self.summary.pack(fill='x', padx=10, pady=(0, 10))

    def load_data(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            rows = BankDAO.get_table_data('operations')
            total = 0
            paid_total = 0
            zero_count = 0
            for r in rows:
                amount = float(r.amount or 0)
                total += amount
                if amount > 0:
                    paid_total += amount
                else:
                    zero_count += 1
                self.tree.insert('', 'end', values=(fmt(r.operation_date), r.ClientName, r.EmployeeName, r.city, r.operation_type, f'{amount:.2f}', r.description or ''))
            self.summary.config(text=f'Всего операций: {len(rows)} | Денежных операций: {len(rows) - zero_count} | Сервисных операций: {zero_count} | Общая сумма: {total:.2f}')
        except Exception as e:
            messagebox.showerror('Ошибка загрузки журнала', str(e))
