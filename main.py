import tkinter as tk
from forms.login_form import LoginForm


def main():
    root = tk.Tk()
    LoginForm(root)
    root.mainloop()


if __name__ == '__main__':
    main()
