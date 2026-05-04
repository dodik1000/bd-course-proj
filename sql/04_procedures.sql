USE BANKKURS;
GO

CREATE PROCEDURE sp_AddBankOperation
    @client_id INT,
    @employee_id INT,
    @branch_id INT,
    @operation_type NVARCHAR(100),
    @amount DECIMAL(18,2),
    @description NVARCHAR(300)
AS
BEGIN
    INSERT INTO Operations (client_id, employee_id, branch_id, operation_type, amount, description, operation_date)
    VALUES (@client_id, @employee_id, @branch_id, @operation_type, @amount, @description, GETDATE());
END;
GO

CREATE PROCEDURE sp_GetOperationsByPeriod
    @date_from DATE,
    @date_to DATE
AS
BEGIN
    SELECT * FROM Operations
    WHERE operation_date BETWEEN @date_from AND @date_to
    ORDER BY operation_date DESC;
END;
GO

CREATE PROCEDURE sp_GetBranchSummary
    @branch_id INT
AS
BEGIN
    SELECT operation_type, COUNT(*) AS OperationsCount, SUM(amount) AS TotalAmount
    FROM Operations
    WHERE branch_id = @branch_id
    GROUP BY operation_type;
END;
GO
