USE BANKKURS;
GO

CREATE TABLE AppUsers
(
    user_id INT IDENTITY(1,1) PRIMARY KEY,
    login NVARCHAR(50) NOT NULL UNIQUE,
    password NVARCHAR(100) NOT NULL,
    role NVARCHAR(20) NOT NULL CHECK (role IN (N'admin', N'user')),
    full_name NVARCHAR(150) NOT NULL,
    is_active BIT NOT NULL DEFAULT 1
);
GO

CREATE TABLE Branches
(
    branch_id INT IDENTITY(1,1) PRIMARY KEY,
    city NVARCHAR(100) NOT NULL,
    address NVARCHAR(200) NOT NULL,
    phone NVARCHAR(30),
    manager_name NVARCHAR(150)
);
GO

CREATE TABLE Employees
(
    EmployeeID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    MiddleName NVARCHAR(50),
    Position NVARCHAR(100) NOT NULL,
    HireDate DATE NOT NULL DEFAULT GETDATE(),
    Salary DECIMAL(18,2) NOT NULL,
    BranchID INT NULL,
    CONSTRAINT FK_Employees_Branches FOREIGN KEY (BranchID) REFERENCES Branches(branch_id)
);
GO

CREATE TABLE Clients
(
    client_id INT IDENTITY(1,1) PRIMARY KEY,
    first_name NVARCHAR(50) NOT NULL,
    last_name NVARCHAR(50) NOT NULL,
    passport_num NVARCHAR(30) NOT NULL UNIQUE,
    phone NVARCHAR(30),
    email NVARCHAR(100),
    created_at DATE NOT NULL DEFAULT GETDATE()
);
GO

CREATE TABLE DepositTypes
(
    type_id INT IDENTITY(1,1) PRIMARY KEY,
    type_name NVARCHAR(100) NOT NULL,
    interest_rate DECIMAL(5,2) NOT NULL,
    term_months INT NOT NULL
);
GO

CREATE TABLE Deposits
(
    deposit_id INT IDENTITY(1,1) PRIMARY KEY,
    client_id INT NOT NULL,
    type_id INT NOT NULL,
    branch_id INT NOT NULL,
    amount DECIMAL(18,2) NOT NULL,
    open_date DATE NOT NULL DEFAULT GETDATE(),
    status NVARCHAR(30) NOT NULL DEFAULT N'active',
    CONSTRAINT FK_Deposits_Clients FOREIGN KEY (client_id) REFERENCES Clients(client_id),
    CONSTRAINT FK_Deposits_DepositTypes FOREIGN KEY (type_id) REFERENCES DepositTypes(type_id),
    CONSTRAINT FK_Deposits_Branches FOREIGN KEY (branch_id) REFERENCES Branches(branch_id)
);
GO

CREATE TABLE Operations
(
    operation_id INT IDENTITY(1,1) PRIMARY KEY,
    client_id INT NOT NULL,
    employee_id INT NULL,
    branch_id INT NOT NULL,
    operation_type NVARCHAR(100) NOT NULL,
    amount DECIMAL(18,2) NOT NULL,
    description NVARCHAR(300),
    operation_date DATE NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_Operations_Clients FOREIGN KEY (client_id) REFERENCES Clients(client_id),
    CONSTRAINT FK_Operations_Employees FOREIGN KEY (employee_id) REFERENCES Employees(EmployeeID),
    CONSTRAINT FK_Operations_Branches FOREIGN KEY (branch_id) REFERENCES Branches(branch_id)
);
GO

INSERT INTO AppUsers (login, password, role, full_name, is_active) VALUES
(N'admin', N'admin123', N'admin', N'Администратор системы', 1),
(N'user', N'user123', N'user', N'Обычный пользователь', 1);
GO

INSERT INTO Branches (city, address, phone, manager_name) VALUES
(N'Гомель', N'ул. Советская, 25', N'+375232123456', N'Смирнов П. А.'),
(N'Минск', N'ул. Дзержинского, 83', N'+375333517564', N'Иванов И. И.'),
(N'Брест', N'ул. Советская, 15', N'+375293333333', N'Петрова А. С.'),
(N'Витебск', N'ул. Ленина, 45', N'+375212111111', N'Кравцов Д. Н.'),
(N'Могилев', N'пр-т Мира, 18', N'+375222222222', N'Соколова Е. П.'),
(N'Гродно', N'ул. Советская, 33', N'+375152333333', N'Беляев А. В.'),
(N'Барановичи', N'ул. Брестская, 7', N'+375163444444', N'Романова И. С.'),
(N'Пинск', N'ул. Центральная, 12', N'+375165555555', N'Мельник О. В.');
GO

INSERT INTO Employees (FirstName, LastName, MiddleName, Position, HireDate, Salary, BranchID) VALUES
(N'Иван', N'Иванов', N'Иванович', N'Менеджер по вкладам', '2026-02-05', 50000, 1),
(N'Мария', N'Петрова', N'Сергеевна', N'Старший кассир', '2026-02-05', 45000, 1),
(N'Алексей', N'Сидоров', N'Алексеевич', N'Кредитный специалист', '2026-02-05', 55000, 2),
(N'Ольга', N'Смирнова', N'Владимировна', N'Операционист', '2026-02-05', 40000, 2),
(N'Сергей', N'Михайлов', N'Андреевич', N'Менеджер по вкладам', '2025-05-14', 52000, 3),
(N'Татьяна', N'Егорова', N'Игоревна', N'Кассир', '2025-09-01', 43000, 4),
(N'Максим', N'Фролов', N'Олегович', N'Кредитный специалист', '2025-12-11', 57000, 5),
(N'Ирина', N'Семенова', N'Павловна', N'Бухгалтер', '2024-04-21', 61000, 6),
(N'Артем', N'Волков', N'Сергеевич', N'Консультант', '2026-01-18', 41000, 7),
(N'Марина', N'Крылова', N'Владимировна', N'Операционист', '2026-03-06', 40500, 8),
(N'Павел', N'Зайцев', N'Николаевич', N'Начальник отдела', '2023-10-10', 78000, 1),
(N'Анна', N'Беляева', N'Дмитриевна', N'Менеджер по вкладам', '2024-02-25', 53500, 2);
GO

INSERT INTO Clients (first_name, last_name, passport_num, phone, email) VALUES
(N'Александр', N'Смирнов', N'AB1234567', N'+375291234567', N'smirnov@mail.com'),
(N'Мария', N'Кузнецова', N'CD7654321', N'+375297654321', N'kuznetsova@mail.com'),
(N'Дмитрий', N'Орлов', N'EF4567890', N'+375294567890', N'orlov@mail.com'),
(N'Игорь', N'Морозов', N'MP1234567', N'+375291010101', N'morozov@mail.com'),
(N'Ольга', N'Васильева', N'MP2345678', N'+375292020202', N'vasileva@mail.com'),
(N'Никита', N'Федоров', N'MP3456789', N'+375293030303', N'fedorov@mail.com'),
(N'Екатерина', N'Новикова', N'MP4567890', N'+375294040404', N'novikova@mail.com'),
(N'Андрей', N'Павлов', N'MP5678901', N'+375295050505', N'pavlov@mail.com'),
(N'Светлана', N'Козлова', N'MP6789012', N'+375296060606', N'kozlova@mail.com'),
(N'Денис', N'Соколов', N'MP7890123', N'+375297070707', N'sokolov@mail.com'),
(N'Алина', N'Лебедева', N'MP8901234', N'+375298080808', N'lebedeva@mail.com'),
(N'Виктор', N'Громов', N'GH9012345', N'+375299090909', N'gromov@mail.com');
GO

INSERT INTO DepositTypes (type_name, interest_rate, term_months) VALUES
(N'Накопительный', 7.50, 12),
(N'Срочный', 10.00, 24),
(N'До востребования', 3.00, 0),
(N'Пенсионный', 8.25, 18),
(N'Детский', 6.75, 36),
(N'Премиальный', 11.50, 24),
(N'Краткосрочный', 5.25, 6),
(N'Валютный', 4.00, 12);
GO

INSERT INTO Deposits (client_id, type_id, branch_id, amount, open_date, status) VALUES
(1, 1, 1, 5000, '2026-02-10', N'active'),
(2, 2, 2, 12000, '2026-02-15', N'active'),
(3, 3, 3, 3000, '2026-03-20', N'active'),
(4, 4, 4, 8500, '2026-04-12', N'active'),
(5, 5, 5, 15000, '2026-05-08', N'active'),
(6, 6, 6, 7000, '2026-06-19', N'closed'),
(7, 7, 7, 22000, '2026-07-03', N'active'),
(8, 8, 8, 4500, '2026-08-14', N'frozen'),
(9, 1, 1, 9300, '2026-09-01', N'active'),
(10, 2, 2, 11000, '2026-10-22', N'active'),
(11, 6, 3, 30000, '2026-11-05', N'active'),
(12, 4, 4, 6700, '2026-12-01', N'active');
GO

INSERT INTO Operations (client_id, employee_id, branch_id, operation_type, amount, description, operation_date) VALUES
(1, 1, 1, N'Открытие вклада', 5000, N'Открыт накопительный вклад', '2026-02-10'),
(2, 3, 2, N'Открытие вклада', 12000, N'Открыт срочный вклад', '2026-02-15'),
(3, 4, 3, N'Пополнение', 3000, N'Пополнение счета клиента', '2026-03-20'),
(4, 5, 4, N'Открытие вклада', 8500, N'Открыт пенсионный вклад', '2026-04-12'),
(5, 7, 5, N'Открытие вклада', 15000, N'Открыт детский вклад', '2026-05-08'),
(6, 8, 6, N'Закрытие вклада', 7000, N'Закрыт премиальный вклад по заявлению клиента', '2026-06-19'),
(7, 9, 7, N'Открытие вклада', 22000, N'Открыт краткосрочный вклад', '2026-07-03'),
(8, 10, 8, N'Заморозка вклада', 4500, N'Вклад временно заморожен', '2026-08-14'),
(9, 11, 1, N'Пополнение', 9300, N'Пополнение накопительного вклада', '2026-09-01'),
(10, 12, 2, N'Открытие вклада', 11000, N'Открыт срочный вклад', '2026-10-22'),
(11, 1, 3, N'Открытие вклада', 30000, N'Открыт премиальный вклад', '2026-11-05'),
(12, 2, 4, N'Открытие вклада', 6700, N'Открыт пенсионный вклад', '2026-12-01'),
(1, 3, 1, N'Пополнение', 2500, N'Дополнительное пополнение вклада', '2026-02-20'),
(2, 4, 2, N'Частичное снятие', 2000, N'Частичное снятие средств со вклада', '2026-03-02'),
(3, 5, 3, N'Консультация', 0, N'Консультация по условиям вкладов', '2026-03-25'),
(4, 6, 4, N'Пополнение', 1500, N'Пополнение пенсионного вклада', '2026-04-20'),
(5, 7, 5, N'Начисление процентов', 420, N'Плановое начисление процентов', '2026-06-01'),
(6, 8, 6, N'Выдача справки', 0, N'Справка о закрытии вклада', '2026-06-21'),
(7, 9, 7, N'Пополнение', 5000, N'Пополнение краткосрочного вклада', '2026-07-15'),
(8, 10, 8, N'Разморозка вклада', 0, N'Снятие ограничения по вкладу', '2026-08-28'),
(9, 11, 1, N'Частичное снятие', 1200, N'Частичное снятие по заявлению клиента', '2026-09-12'),
(10, 12, 2, N'Начисление процентов', 310, N'Плановое начисление процентов', '2026-11-01'),
(11, 1, 3, N'Пополнение', 10000, N'Дополнительное пополнение премиального вклада', '2026-11-18'),
(12, 2, 4, N'Консультация', 0, N'Консультация по продлению вклада', '2026-12-10'),
(1, 5, 1, N'Изменение условий', 0, N'Изменены условия обслуживания вклада', '2026-12-15'),
(2, 6, 2, N'Выдача справки', 0, N'Выдана справка о наличии вклада', '2026-12-18'),
(3, 7, 3, N'Закрытие вклада', 3000, N'Закрыт вклад до востребования', '2026-12-20'),
(4, 8, 4, N'Начисление процентов', 180, N'Плановое начисление процентов', '2026-12-22'),
(5, 9, 5, N'Пополнение', 2500, N'Пополнение детского вклада', '2026-12-24'),
(6, 10, 6, N'Консультация', 0, N'Консультация по повторному открытию вклада', '2026-12-26');
GO
