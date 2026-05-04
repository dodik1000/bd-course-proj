import tkinter as tk
from tkinter import ttk, messagebox

from dao.bank_dao import BankDAO
from forms.main_form import MainForm


class LoginForm:
    def __init__(self, root):
        self.root = root
        self.root.title('Вход в систему BANKKURS')
        self.root.geometry('420x300')
        self.root.resizable(False, False)

        self._build()

    def _build(self):
        wrapper = ttk.Frame(self.root, padding=25)
        wrapper.pack(fill='both', expand=True)

        ttk.Label(wrapper, text='Информационная система банка', font=('Arial', 14, 'bold')).pack(pady=(0, 15))

        form = ttk.LabelFrame(wrapper, text='Авторизация', padding=15)
        form.pack(fill='x')

        ttk.Label(form, text='Логин:').grid(row=0, column=0, padx=5, pady=8, sticky='w')
        self.login_entry = ttk.Entry(form, width=30)
        self.login_entry.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(form, text='Пароль:').grid(row=1, column=0, padx=5, pady=8, sticky='w')
        self.password_entry = ttk.Entry(form, width=30, show='*')
        self.password_entry.grid(row=1, column=1, padx=5, pady=8)

        ttk.Button(form, text='Войти', command=self.login).grid(row=2, column=0, columnspan=2, pady=12)

        info = (
            'Тестовые пользователи:\n'
            'admin / admin123 — администратор\n'
            'user / user123 — пользователь'
        )
        ttk.Label(wrapper, text=info, foreground='blue').pack(pady=15)

        self.login_entry.insert(0, 'admin')
        self.password_entry.insert(0, 'admin123')
        self.root.bind('<Return>', lambda event: self.login())

    def login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()

        if not login or not password:
            messagebox.showwarning('Ошибка', 'Введите логин и пароль')
            return

        user = BankDAO.authenticate_user(login, password)

        if not user:
            messagebox.showerror('Ошибка входа', 'Неверный логин или пароль')
            return

        for widget in self.root.winfo_children():
            widget.destroy()

        MainForm(self.root, user)
