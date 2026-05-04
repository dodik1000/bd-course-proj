BANKKURS Project

Запуск:
1. В SSMS выполнить SQL-файлы по порядку:
   01_create_database.sql
   02_tables.sql
   03_views.sql
   04_procedures.sql
   05_functions.sql
   06_triggers.sql

2. Установить библиотеки:
   pip install pyodbc python-docx

3. Запустить:
   python main.py

Пользователи для входа:
admin / admin123  - администратор. Полный доступ ко всем таблицам, справочникам, пользователям, отчетам.
user / user123    - пользователь. Может просматривать вклады и формировать отчеты.

Важно:
- ID первичных ключей в формах не выводятся.
- ID используются внутри приложения для изменения и удаления.
- Отчеты поддерживают фильтрацию по периоду, филиалу, типу операции и клиенту.
- Экспорт отчетов выполняется в Word.

ORM и LINQ-подобные запросы
---------------------------
В проект добавлена отдельная вкладка администратора "ORM и LINQ".

Для нее нужна библиотека SQLAlchemy:

    pip install sqlalchemy pyodbc python-docx

Реализация:
- orm/models.py — ORM-модели таблиц AppUsers, Branches, Employees, Clients, DepositTypes, Deposits, Operations.
- orm/session.py — подключение SQLAlchemy к SQL Server через pyodbc.
- services/orm_service.py — ORM-запросы и LINQ-подобные операции.
- forms/orm_linq_form.py — отдельная вкладка с демонстрацией запросов.
