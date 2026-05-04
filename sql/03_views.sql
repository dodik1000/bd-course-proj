USE BANKKURS;
GO

CREATE VIEW vw_EmployeesWithBranches AS
SELECT e.EmployeeID, e.FirstName, e.LastName, e.MiddleName, e.Position, e.HireDate, e.Salary,
       b.city AS BranchCity, b.address AS BranchAddress
FROM Employees e
LEFT JOIN Branches b ON e.BranchID = b.branch_id;
GO

CREATE VIEW vw_DepositsFullInfo AS
SELECT d.deposit_id, c.last_name + N' ' + c.first_name AS ClientName,
       dt.type_name, b.city, d.amount, d.open_date, d.status
FROM Deposits d
JOIN Clients c ON d.client_id = c.client_id
JOIN DepositTypes dt ON d.type_id = dt.type_id
JOIN Branches b ON d.branch_id = b.branch_id;
GO

CREATE VIEW vw_OperationsSummary AS
SELECT b.city, o.operation_type, COUNT(*) AS OperationsCount, SUM(o.amount) AS TotalAmount, AVG(o.amount) AS AvgAmount
FROM Operations o
JOIN Branches b ON o.branch_id = b.branch_id
GROUP BY b.city, o.operation_type;
GO
