USE BANKKURS;
GO

CREATE TRIGGER trg_CheckEmployeeSalary
ON Employees
AFTER INSERT, UPDATE
AS
BEGIN
    IF EXISTS (SELECT 1 FROM inserted WHERE Salary < 0)
    BEGIN
        RAISERROR(N'Оклад не может быть отрицательным', 16, 1);
        ROLLBACK TRANSACTION;
    END
END;
GO

CREATE TRIGGER trg_CheckDepositAmount
ON Deposits
AFTER INSERT, UPDATE
AS
BEGIN
    IF EXISTS (SELECT 1 FROM inserted WHERE amount <= 0)
    BEGIN
        RAISERROR(N'Сумма вклада должна быть больше нуля', 16, 1);
        ROLLBACK TRANSACTION;
    END
END;
GO

CREATE TRIGGER trg_CheckOperationAmount
ON Operations
AFTER INSERT, UPDATE
AS
BEGIN
    IF EXISTS (SELECT 1 FROM inserted WHERE amount <= 0)
    BEGIN
        RAISERROR(N'Сумма операции должна быть больше нуля', 16, 1);
        ROLLBACK TRANSACTION;
    END
END;
GO
