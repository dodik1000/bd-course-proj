import tkinter as tk
from tkinter import ttk, messagebox

from forms.utils import fmt
from services.orm_service import OrmService, LinqService


class OrmLinqForm(ttk.Frame):
    def __init__(self, notebook):
        super().__init__(notebook)
        notebook.add(self, text="ORM и LINQ")

        self.tree = None
        self.summary = None
        self._build()

    def _build(self):
        title = ttk.Label(
            self,
            text="ORM-запросы SQLAlchemy и LINQ-подобные операции Python",
            font=("Arial", 15, "bold")
        )
        title.pack(anchor="w", padx=10, pady=(10, 5))

        info = ttk.Label(
            self,
            text=(
                "ORM используется для работы с таблицами как с объектами Python. "
                "LINQ-подобная логика реализована через filter/sorted/groupby-подходы над коллекциями объектов."
            ),
            foreground="blue"
        )
        info.pack(anchor="w", padx=10, pady=(0, 10))

        control = ttk.LabelFrame(self, text="Запросы", padding=10)
        control.pack(fill="x", padx=10, pady=5)

        ttk.Label(control, text="Мин. сумма вклада:").grid(row=0, column=0, padx=5, pady=5)
        self.min_amount_entry = ttk.Entry(control, width=15)
        self.min_amount_entry.grid(row=0, column=1, padx=5, pady=5)
        self.min_amount_entry.insert(0, "5000")

        ttk.Label(control, text="Должность:").grid(row=0, column=2, padx=5, pady=5)
        self.position_entry = ttk.Entry(control, width=25)
        self.position_entry.grid(row=0, column=3, padx=5, pady=5)
        self.position_entry.insert(0, "Менеджер")

        ttk.Button(control, text="ORM: активные вклады", command=self.show_active_deposits_orm).grid(row=1, column=0, padx=5, pady=8)
        ttk.Button(control, text="ORM: итоги по типам вкладов", command=self.show_deposit_type_totals_orm).grid(row=1, column=1, padx=5, pady=8)
        ttk.Button(control, text="LINQ: сотрудники по окладу", command=self.show_employees_sorted_linq).grid(row=1, column=2, padx=5, pady=8)
        ttk.Button(control, text="LINQ: фильтр по должности", command=self.show_employees_filtered_linq).grid(row=1, column=3, padx=5, pady=8)
        ttk.Button(control, text="LINQ: группировка операций", command=self.show_operations_grouped_linq).grid(row=1, column=4, padx=5, pady=8)

        self.table_frame = ttk.LabelFrame(self, text="Результат", padding=5)
        self.table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.summary = ttk.Label(self, text="", font=("Arial", 11, "bold"))
        self.summary.pack(fill="x", padx=10, pady=(0, 10))

        self.create_tree(["Показатель", "Значение"], [300, 300])

    def create_tree(self, columns, widths):
        for child in self.table_frame.winfo_children():
            child.destroy()

        self.tree = ttk.Treeview(self.table_frame, columns=columns, show="headings", height=20)
        for column, width in zip(columns, widths):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=width)

        scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def clear_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def get_min_amount(self):
        text = self.min_amount_entry.get().strip().replace(",", ".")
        return float(text) if text else 0

    def show_active_deposits_orm(self):
        try:
            min_amount = self.get_min_amount()
            rows = OrmService.get_active_deposits_min_amount(min_amount)

            headers = ["Клиент", "Тип вклада", "Филиал", "Сумма", "Дата", "Статус"]
            self.create_tree(headers, [220, 180, 150, 120, 120, 110])
            self.clear_tree()

            total = 0
            for deposit in rows:
                amount = float(deposit.amount or 0)
                total += amount
                self.tree.insert("", "end", values=(
                    deposit.client.full_name,
                    deposit.deposit_type.type_name,
                    deposit.branch.city,
                    f"{amount:.2f}",
                    fmt(deposit.open_date),
                    deposit.status
                ))

            self.summary.config(text=f"ORM-запрос: найдено активных вкладов: {len(rows)} | сумма: {total:.2f}")
        except Exception as e:
            messagebox.showerror("Ошибка ORM-запроса", str(e))

    def show_deposit_type_totals_orm(self):
        try:
            rows = OrmService.get_deposits_total_by_type_orm()
            headers = ["Тип вклада", "Количество", "Общая сумма", "Средняя сумма"]
            self.create_tree(headers, [240, 120, 160, 160])
            self.clear_tree()

            total = 0
            for row in rows:
                row_total = float(row.total or 0)
                total += row_total
                self.tree.insert("", "end", values=(
                    row.type_name,
                    row.count,
                    f"{row_total:.2f}",
                    f"{float(row.avg or 0):.2f}"
                ))

            self.summary.config(text=f"ORM aggregate: типов вкладов: {len(rows)} | общая сумма: {total:.2f}")
        except Exception as e:
            messagebox.showerror("Ошибка ORM-запроса", str(e))

    def show_employees_sorted_linq(self):
        try:
            rows = LinqService.employees_sorted_by_salary_desc()
            headers = ["Сотрудник", "Должность", "Филиал", "Оклад"]
            self.create_tree(headers, [240, 200, 160, 120])
            self.clear_tree()

            for emp in rows:
                self.tree.insert("", "end", values=(
                    emp.full_name,
                    emp.Position,
                    emp.branch.city if emp.branch else "Не указан",
                    f"{float(emp.Salary):.2f}"
                ))

            self.summary.config(text=f"LINQ-подобная сортировка: сотрудников: {len(rows)}")
        except Exception as e:
            messagebox.showerror("Ошибка LINQ-запроса", str(e))

    def show_employees_filtered_linq(self):
        try:
            position = self.position_entry.get().strip()
            rows = LinqService.employees_filtered_by_position(position)
            headers = ["Сотрудник", "Должность", "Филиал", "Оклад"]
            self.create_tree(headers, [240, 200, 160, 120])
            self.clear_tree()

            for emp in rows:
                self.tree.insert("", "end", values=(
                    emp.full_name,
                    emp.Position,
                    emp.branch.city if emp.branch else "Не указан",
                    f"{float(emp.Salary):.2f}"
                ))

            self.summary.config(text=f"LINQ-подобная фильтрация по должности '{position}': найдено {len(rows)}")
        except Exception as e:
            messagebox.showerror("Ошибка LINQ-запроса", str(e))

    def show_operations_grouped_linq(self):
        try:
            rows = LinqService.operations_grouped_by_branch()
            headers = ["Филиал", "Количество операций", "Общая сумма", "Средняя сумма"]
            self.create_tree(headers, [220, 170, 160, 160])
            self.clear_tree()

            total = 0
            for item in rows:
                total += item["total"]
                self.tree.insert("", "end", values=(
                    item["city"],
                    item["count"],
                    f"{item['total']:.2f}",
                    f"{item['avg']:.2f}"
                ))

            self.summary.config(text=f"LINQ-подобная группировка: филиалов {len(rows)} | сумма {total:.2f}")
        except Exception as e:
            messagebox.showerror("Ошибка LINQ-запроса", str(e))
