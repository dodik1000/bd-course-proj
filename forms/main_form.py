import tkinter as tk
from tkinter import ttk, messagebox

from dao.bank_dao import BankDAO
from forms.table_form import TableForm
from forms.journal_form import JournalForm
from forms.reports_form import ReportsForm
from forms.user_deposits_form import UserDepositsForm
from forms.orm_linq_form import OrmLinqForm


class MainForm:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.role = user.role
        self.root.title(f'Информационная система банка BANKKURS — {user.full_name} ({user.role})')
        self.root.geometry('1700x900')

        top = ttk.Frame(root)
        top.pack(fill='x', padx=10, pady=(10, 0))

        role_text = 'Администратор' if self.role == 'admin' else 'Клиент / обычный пользователь'
        ttk.Label(
            top,
            text=f'Текущий пользователь: {user.full_name} | Роль: {role_text}',
            font=('Arial', 10, 'bold')
        ).pack(side='left')

        ttk.Button(top, text='Выйти', command=self.logout).pack(side='right')

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        self.create_tabs()

    def is_admin(self):
        return self.role == 'admin'

    def logout(self):
        if not messagebox.askyesno('Выход', 'Выйти из учетной записи?'):
            return

        from forms.login_form import LoginForm

        for widget in self.root.winfo_children():
            widget.destroy()

        LoginForm(self.root)

    def create_tabs(self):
        if self.is_admin():
            JournalForm(self.notebook, can_edit=True)
            self.create_admin_tabs()
            ReportsForm(self.notebook, role=self.role)
            OrmLinqForm(self.notebook)
        else:
            # Обычный пользователь не видит общий журнал, справочники, клиентов, сотрудников и операции.
            # Ему доступен только клиентский режим: оформить вклад, посмотреть свои вклады и получить отчет.
            UserDepositsForm(self.notebook, self.user)

    def create_admin_tabs(self):
        TableForm(
            self.notebook, 'Пользователи', 'users',
            [('Логин', 140, 'login'), ('Роль', 120, 'role'), ('ФИО', 240, 'full_name'), ('Активен', 90, 'is_active')],
            [
                {'name': 'login', 'label': 'Логин', 'required': True, 'source_attr': 'login'},
                {'name': 'password', 'label': 'Пароль', 'required': True},
                {'name': 'role', 'label': 'Роль admin/user', 'required': True, 'source_attr': 'role'},
                {'name': 'full_name', 'label': 'ФИО', 'required': True, 'source_attr': 'full_name'},
                {'name': 'is_active', 'label': 'Активен 1/0', 'required': True, 'type': 'int', 'source_attr': 'is_active'},
            ],
            'INSERT INTO AppUsers (login, password, role, full_name, is_active) VALUES (?, ?, ?, ?, ?)',
            'UPDATE AppUsers SET login=?, password=?, role=?, full_name=?, is_active=? WHERE user_id=?',
            'DELETE FROM AppUsers WHERE user_id=?',
            'user_id'
        )

        TableForm(
            self.notebook, 'Филиалы', 'branches',
            [('Город', 160, 'city'), ('Адрес', 280, 'address'), ('Телефон', 160, 'phone'), ('Управляющий', 180, 'manager_name')],
            [
                {'name': 'city', 'label': 'Город', 'required': True, 'source_attr': 'city'},
                {'name': 'address', 'label': 'Адрес', 'required': True, 'source_attr': 'address'},
                {'name': 'phone', 'label': 'Телефон', 'source_attr': 'phone'},
                {'name': 'manager_name', 'label': 'Управляющий', 'source_attr': 'manager_name'},
            ],
            'INSERT INTO Branches (city, address, phone, manager_name) VALUES (?, ?, ?, ?)',
            'UPDATE Branches SET city=?, address=?, phone=?, manager_name=? WHERE branch_id=?',
            'DELETE FROM Branches WHERE branch_id=?',
            'branch_id'
        )

        TableForm(
            self.notebook, 'Сотрудники', 'employees',
            [('Имя', 130, 'FirstName'), ('Фамилия', 130, 'LastName'), ('Отчество', 150, 'MiddleName'), ('Должность', 180, 'Position'), ('Дата приема', 120, 'HireDate'), ('Оклад', 120, 'Salary'), ('Филиал', 150, 'BranchCity')],
            [
                {'name': 'FirstName', 'label': 'Имя', 'required': True, 'source_attr': 'FirstName'},
                {'name': 'LastName', 'label': 'Фамилия', 'required': True, 'source_attr': 'LastName'},
                {'name': 'MiddleName', 'label': 'Отчество', 'source_attr': 'MiddleName'},
                {'name': 'Position', 'label': 'Должность', 'required': True, 'source_attr': 'Position'},
                {'name': 'Salary', 'label': 'Оклад', 'required': True, 'type': 'float', 'source_attr': 'Salary'},
                {'name': 'BranchID', 'label': 'Филиал', 'type': 'combo', 'loader': BankDAO.get_branches, 'display_attr': 'BranchCity'},
            ],
            'INSERT INTO Employees (FirstName, LastName, MiddleName, Position, Salary, HireDate, BranchID) VALUES (?, ?, ?, ?, ?, GETDATE(), ?)',
            'UPDATE Employees SET FirstName=?, LastName=?, MiddleName=?, Position=?, Salary=?, BranchID=? WHERE EmployeeID=?',
            'DELETE FROM Employees WHERE EmployeeID=?',
            'EmployeeID'
        )

        self.create_common_work_tabs(allow_update=True, allow_delete=True)

    def create_user_tabs(self):
        # Пользователь может регистрировать клиентов, открывать вклады и добавлять операции.
        # Справочники, сотрудники, филиалы и типы вкладов ему недоступны для изменения.
        self.create_common_work_tabs(allow_update=False, allow_delete=False)

    def create_common_work_tabs(self, allow_update, allow_delete):
        TableForm(
            self.notebook, 'Клиенты', 'clients',
            [('Имя', 130, 'first_name'), ('Фамилия', 130, 'last_name'), ('Паспорт', 140, 'passport_num'), ('Телефон', 160, 'phone'), ('Email', 200, 'email'), ('Дата регистрации', 140, 'created_at')],
            [
                {'name': 'first_name', 'label': 'Имя', 'required': True, 'source_attr': 'first_name'},
                {'name': 'last_name', 'label': 'Фамилия', 'required': True, 'source_attr': 'last_name'},
                {'name': 'passport_num', 'label': 'Паспорт', 'required': True, 'source_attr': 'passport_num'},
                {'name': 'phone', 'label': 'Телефон', 'source_attr': 'phone'},
                {'name': 'email', 'label': 'Email', 'source_attr': 'email'},
            ],
            'INSERT INTO Clients (first_name, last_name, passport_num, phone, email, created_at) VALUES (?, ?, ?, ?, ?, GETDATE())',
            'UPDATE Clients SET first_name=?, last_name=?, passport_num=?, phone=?, email=? WHERE client_id=?',
            'DELETE FROM Clients WHERE client_id=?',
            'client_id',
            allow_add=True,
            allow_update=allow_update,
            allow_delete=allow_delete
        )

        if self.is_admin():
            TableForm(
                self.notebook, 'Типы вкладов', 'deposit_types',
                [('Название', 220, 'type_name'), ('Процентная ставка', 160, 'interest_rate'), ('Срок, мес.', 120, 'term_months')],
                [
                    {'name': 'type_name', 'label': 'Название', 'required': True, 'source_attr': 'type_name'},
                    {'name': 'interest_rate', 'label': 'Процентная ставка', 'required': True, 'type': 'float', 'source_attr': 'interest_rate'},
                    {'name': 'term_months', 'label': 'Срок, мес.', 'required': True, 'type': 'int', 'source_attr': 'term_months'},
                ],
                'INSERT INTO DepositTypes (type_name, interest_rate, term_months) VALUES (?, ?, ?)',
                'UPDATE DepositTypes SET type_name=?, interest_rate=?, term_months=? WHERE type_id=?',
                'DELETE FROM DepositTypes WHERE type_id=?',
                'type_id'
            )

        TableForm(
            self.notebook, 'Вклады', 'deposits',
            [('Клиент', 220, 'ClientName'), ('Тип вклада', 180, 'type_name'), ('Филиал', 150, 'city'), ('Сумма', 130, 'amount'), ('Дата открытия', 130, 'open_date'), ('Статус', 120, 'status')],
            [
                {'name': 'client_id', 'label': 'Клиент', 'required': True, 'type': 'combo', 'loader': BankDAO.get_clients, 'display_attr': 'ClientName'},
                {'name': 'type_id', 'label': 'Тип вклада', 'required': True, 'type': 'combo', 'loader': BankDAO.get_deposit_types, 'display_attr': 'type_name'},
                {'name': 'branch_id', 'label': 'Филиал', 'required': True, 'type': 'combo', 'loader': BankDAO.get_branches, 'display_attr': 'city'},
                {'name': 'amount', 'label': 'Сумма', 'required': True, 'type': 'float', 'source_attr': 'amount'},
                {'name': 'status', 'label': 'Статус', 'required': True, 'source_attr': 'status'},
            ],
            'INSERT INTO Deposits (client_id, type_id, branch_id, amount, open_date, status) VALUES (?, ?, ?, ?, GETDATE(), ?)',
            'UPDATE Deposits SET client_id=?, type_id=?, branch_id=?, amount=?, status=? WHERE deposit_id=?',
            'DELETE FROM Deposits WHERE deposit_id=?',
            'deposit_id',
            allow_add=True,
            allow_update=allow_update,
            allow_delete=allow_delete
        )

        TableForm(
            self.notebook, 'Операции банка', 'operations',
            [('Дата', 120, 'operation_date'), ('Клиент', 220, 'ClientName'), ('Сотрудник', 220, 'EmployeeName'), ('Филиал', 150, 'city'), ('Тип операции', 160, 'operation_type'), ('Сумма', 130, 'amount'), ('Описание', 300, 'description')],
            [
                {'name': 'client_id', 'label': 'Клиент', 'required': True, 'type': 'combo', 'loader': BankDAO.get_clients, 'display_attr': 'ClientName'},
                {'name': 'employee_id', 'label': 'Сотрудник', 'type': 'combo', 'loader': BankDAO.get_employees, 'display_attr': 'EmployeeName'},
                {'name': 'branch_id', 'label': 'Филиал', 'required': True, 'type': 'combo', 'loader': BankDAO.get_branches, 'display_attr': 'city'},
                {'name': 'operation_type', 'label': 'Тип операции', 'required': True, 'source_attr': 'operation_type'},
                {'name': 'amount', 'label': 'Сумма', 'required': True, 'type': 'float', 'source_attr': 'amount'},
                {'name': 'description', 'label': 'Описание', 'source_attr': 'description'},
            ],
            'INSERT INTO Operations (client_id, employee_id, branch_id, operation_type, amount, description, operation_date) VALUES (?, ?, ?, ?, ?, ?, GETDATE())',
            'UPDATE Operations SET client_id=?, employee_id=?, branch_id=?, operation_type=?, amount=?, description=? WHERE operation_id=?',
            'DELETE FROM Operations WHERE operation_id=?',
            'operation_id',
            allow_add=True,
            allow_update=allow_update,
            allow_delete=allow_delete
        )
