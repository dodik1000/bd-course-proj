import pyodbc
from tkinter import messagebox
from config import CONNECTION_STRING


def create_connection(show_error=True):
    try:
        return pyodbc.connect(CONNECTION_STRING, timeout=5)
    except pyodbc.Error as e:
        if show_error:
            messagebox.showerror("Ошибка подключения", f"Не удалось подключиться к базе данных:\n{e}")
        return None
