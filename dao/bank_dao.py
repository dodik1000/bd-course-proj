from database.db import create_connection


class BankDAO:
    @staticmethod
    def fetch_all(sql, params=None):
        conn = create_connection()
        if not conn:
            return []
        try:
            cur = conn.cursor()
            cur.execute(sql, params or [])
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def fetch_one(sql, params=None):
        conn = create_connection()
        if not conn:
            return None
        try:
            cur = conn.cursor()
            cur.execute(sql, params or [])
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def execute(sql, params=None):
        conn = create_connection()
        if not conn:
            return False
        try:
            cur = conn.cursor()
            cur.execute(sql, params or [])
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def authenticate_user(login, password):
        return BankDAO.fetch_one(
            """
            SELECT user_id, login, role, full_name
            FROM AppUsers
            WHERE login = ? AND password = ? AND is_active = 1
            """,
            [login, password]
        )

    @staticmethod
    def get_branches():
        return BankDAO.fetch_all("SELECT branch_id, city FROM Branches ORDER BY city")

    @staticmethod
    def get_clients():
        return BankDAO.fetch_all(
            "SELECT client_id, last_name + ' ' + first_name AS full_name FROM Clients ORDER BY last_name, first_name"
        )

    @staticmethod
    def get_deposit_types():
        return BankDAO.fetch_all("SELECT type_id, type_name FROM DepositTypes ORDER BY type_name")

    @staticmethod
    def get_employees():
        return BankDAO.fetch_all(
            "SELECT EmployeeID, LastName + ' ' + FirstName AS full_name FROM Employees ORDER BY LastName, FirstName"
        )

    @staticmethod
    def get_operation_types():
        rows = BankDAO.fetch_all("SELECT DISTINCT operation_type FROM Operations ORDER BY operation_type")
        return [r.operation_type for r in rows]

    @staticmethod
    def get_positions():
        rows = BankDAO.fetch_all("SELECT DISTINCT Position FROM Employees WHERE Position IS NOT NULL ORDER BY Position")
        return [r.Position for r in rows]

    @staticmethod
    def get_cities():
        rows = BankDAO.fetch_all("SELECT city FROM Branches ORDER BY city")
        return [r.city for r in rows]

    @staticmethod
    def get_table_data(table_key):
        queries = {
            'users': """
                SELECT user_id, login, role, full_name, is_active
                FROM AppUsers
                ORDER BY user_id
            """,

            'branches': """
                SELECT branch_id, city, address, phone, manager_name
                FROM Branches
                ORDER BY city
            """,

            'employees': """
                SELECT 
                    EmployeeID,
                    FirstName,
                    LastName,
                    ISNULL(MiddleName, '') AS MiddleName,
                    Position,
                    HireDate,
                    Salary,
                    dbo.fn_GetAnnualSalary(Salary) AS AnnualSalary,
                    BranchCity,
                    BranchAddress
                FROM vw_EmployeesWithBranches
                ORDER BY LastName, FirstName
            """,

            'clients': """
                SELECT 
                    client_id,
                    first_name,
                    last_name,
                    dbo.fn_GetClientFullName(last_name, first_name) AS full_name,
                    passport_num,
                    ISNULL(phone, '') AS phone,
                    ISNULL(email, '') AS email,
                    created_at
                FROM Clients
                ORDER BY last_name, first_name
            """,

            'deposit_types': """
                SELECT type_id, type_name, interest_rate, term_months
                FROM DepositTypes
                ORDER BY type_name
            """,

            'deposits': """
                SELECT 
                    deposit_id,
                    ClientName,
                    type_name,
                    city,
                    amount,
                    open_date,
                    status
                FROM vw_DepositsFullInfo
                ORDER BY open_date DESC, deposit_id DESC
            """,

            'operations': """
                SELECT 
                    o.operation_id,
                    o.operation_date,
                    o.client_id,
                    dbo.fn_GetClientFullName(c.last_name, c.first_name) AS ClientName,
                    o.employee_id,
                    ISNULL(e.LastName + N' ' + e.FirstName, N'Не указан') AS EmployeeName,
                    o.branch_id,
                    b.city,
                    o.operation_type,
                    o.amount,
                    ISNULL(o.description, '') AS description
                FROM Operations o
                JOIN Clients c ON o.client_id = c.client_id
                LEFT JOIN Employees e ON o.employee_id = e.EmployeeID
                JOIN Branches b ON o.branch_id = b.branch_id
                ORDER BY o.operation_date DESC, o.operation_id DESC
            """
        }

        return BankDAO.fetch_all(queries[table_key])

    @staticmethod
    def get_report(date_from=None, date_to=None, branch_id=None, operation_type=None, client_id=None):
        if date_from and date_to and not branch_id and not operation_type and not client_id:
            return BankDAO.fetch_all(
                "EXEC sp_GetOperationsByPeriod ?, ?",
                [date_from, date_to]
            )

        sql = """
            SELECT 
                o.operation_id,
                o.operation_date,
                c.last_name + ' ' + c.first_name AS client_name,
                ISNULL(e.LastName + ' ' + e.FirstName, 'Не указан') AS employee_name,
                b.city,
                o.operation_type,
                o.amount,
                o.description
            FROM Operations o
            JOIN Clients c ON o.client_id = c.client_id
            LEFT JOIN Employees e ON o.employee_id = e.EmployeeID
            JOIN Branches b ON o.branch_id = b.branch_id
            WHERE 1 = 1
        """
        params = []

        if date_from:
            sql += " AND o.operation_date >= ?"
            params.append(date_from)

        if date_to:
            sql += " AND o.operation_date <= ?"
            params.append(date_to)

        if branch_id:
            sql += " AND o.branch_id = ?"
            params.append(branch_id)

        if operation_type and operation_type != 'Все':
            sql += " AND o.operation_type = ?"
            params.append(operation_type)

        if client_id:
            sql += " AND o.client_id = ?"
            params.append(client_id)

        sql += " ORDER BY o.operation_date, o.operation_id"
        return BankDAO.fetch_all(sql, params)

    @staticmethod
    def get_summary_by_branch(date_from=None, date_to=None):
        sql = """
            SELECT b.city,
                   COUNT(o.operation_id) AS operation_count,
                   SUM(o.amount) AS total_amount,
                   AVG(o.amount) AS avg_amount,
                   SUM(CASE WHEN o.operation_type = N'Открытие вклада' THEN 1 ELSE 0 END) AS opened_count,
                   SUM(CASE WHEN o.operation_type = N'Закрытие вклада' THEN 1 ELSE 0 END) AS closed_count
            FROM Branches b
            LEFT JOIN Operations o ON b.branch_id = o.branch_id
            WHERE 1 = 1
        """
        params = []
        if date_from:
            sql += " AND (o.operation_date IS NULL OR o.operation_date >= ?)"
            params.append(date_from)
        if date_to:
            sql += " AND (o.operation_date IS NULL OR o.operation_date <= ?)"
            params.append(date_to)
        sql += " GROUP BY b.city ORDER BY b.city"
        return BankDAO.fetch_all(sql, params)

    @staticmethod
    def get_summary_by_type(date_from=None, date_to=None):
        sql = """
            SELECT operation_type,
                   COUNT(*) AS operation_count,
                   SUM(amount) AS total_amount,
                   AVG(amount) AS avg_amount,
                   MIN(amount) AS min_amount,
                   MAX(amount) AS max_amount
            FROM Operations
            WHERE 1 = 1
        """
        params = []
        if date_from:
            sql += " AND operation_date >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND operation_date <= ?"
            params.append(date_to)
        sql += " GROUP BY operation_type ORDER BY operation_type"
        return BankDAO.fetch_all(sql, params)

    @staticmethod
    def get_deposits_summary():
        return BankDAO.fetch_all(
            """
            SELECT dt.type_name,
                   COUNT(d.deposit_id) AS deposits_count,
                   SUM(d.amount) AS total_amount,
                   AVG(d.amount) AS avg_amount,
                   SUM(CASE WHEN d.status = N'active' THEN 1 ELSE 0 END) AS active_count,
                   SUM(CASE WHEN d.status = N'closed' THEN 1 ELSE 0 END) AS closed_count,
                   SUM(CASE WHEN d.status = N'frozen' THEN 1 ELSE 0 END) AS frozen_count
            FROM DepositTypes dt
            LEFT JOIN Deposits d ON dt.type_id = d.type_id
            GROUP BY dt.type_name
            ORDER BY dt.type_name
            """
        )

    @staticmethod
    def get_clients_activity(date_from=None, date_to=None):
        sql = """
            SELECT c.last_name + ' ' + c.first_name AS client_name,
                   COUNT(o.operation_id) AS operation_count,
                   SUM(ISNULL(o.amount, 0)) AS total_amount,
                   MAX(o.operation_date) AS last_operation_date
            FROM Clients c
            LEFT JOIN Operations o ON c.client_id = o.client_id
            WHERE 1 = 1
        """
        params = []
        if date_from:
            sql += " AND (o.operation_date IS NULL OR o.operation_date >= ?)"
            params.append(date_from)
        if date_to:
            sql += " AND (o.operation_date IS NULL OR o.operation_date <= ?)"
            params.append(date_to)
        sql += " GROUP BY c.last_name, c.first_name ORDER BY total_amount DESC"
        return BankDAO.fetch_all(sql, params)

    @staticmethod
    def get_client_deposits(client_id):
        return BankDAO.fetch_all(
            """
            SELECT d.deposit_id,
                   d.client_id,
                   c.last_name + ' ' + c.first_name AS ClientName,
                   d.type_id,
                   dt.type_name,
                   d.branch_id,
                   b.city,
                   d.amount,
                   d.open_date,
                   d.status
            FROM Deposits d
            JOIN Clients c ON d.client_id = c.client_id
            JOIN DepositTypes dt ON d.type_id = dt.type_id
            JOIN Branches b ON d.branch_id = b.branch_id
            WHERE d.client_id = ?
            ORDER BY d.open_date DESC, d.deposit_id DESC
            """,
            [client_id]
        )

    @staticmethod
    def create_user_deposit(client_id, type_id, branch_id, amount):
        conn = create_connection()
        if not conn:
            return False

        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO Deposits (client_id, type_id, branch_id, amount, open_date, status)
                VALUES (?, ?, ?, ?, GETDATE(), N'active')
                """,
                [client_id, type_id, branch_id, amount]
            )

            cur.execute(
                """
                INSERT INTO Operations (client_id, employee_id, branch_id, operation_type, amount, description, operation_date)
                VALUES (?, NULL, ?, N'Открытие вклада', ?, N'Вклад оформлен пользователем через клиентский режим', GETDATE())
                """,
                [client_id, branch_id, amount]
            )

            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()
