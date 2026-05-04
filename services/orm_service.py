from collections import defaultdict
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from orm.session import get_session
from orm.models import Branch, Client, Deposit, DepositType, Employee, Operation


class OrmService:
    @staticmethod
    def get_active_deposits_min_amount(min_amount=0):
        with get_session() as session:
            return (
                session.query(Deposit)
                .options(
                    joinedload(Deposit.client),
                    joinedload(Deposit.deposit_type),
                    joinedload(Deposit.branch)
                )
                .filter(Deposit.status == "active", Deposit.amount >= min_amount)
                .order_by(Deposit.amount.desc())
                .all()
            )

    @staticmethod
    def get_employees_with_branches():
        with get_session() as session:
            return (
                session.query(Employee)
                .options(joinedload(Employee.branch))
                .order_by(Employee.LastName, Employee.FirstName)
                .all()
            )

    @staticmethod
    def add_client_orm(first_name, last_name, passport_num, phone=None, email=None):
        from datetime import date

        with get_session() as session:
            client = Client(
                first_name=first_name,
                last_name=last_name,
                passport_num=passport_num,
                phone=phone,
                email=email,
                created_at=date.today()
            )
            session.add(client)
            session.commit()
            session.refresh(client)
            return client.client_id

    @staticmethod
    def get_deposits_total_by_type_orm():
        with get_session() as session:
            return (
                session.query(
                    DepositType.type_name,
                    func.count(Deposit.deposit_id).label("count"),
                    func.coalesce(func.sum(Deposit.amount), 0).label("total"),
                    func.coalesce(func.avg(Deposit.amount), 0).label("avg")
                )
                .outerjoin(Deposit, Deposit.type_id == DepositType.type_id)
                .group_by(DepositType.type_name)
                .order_by(DepositType.type_name)
                .all()
            )


class LinqService:
    @staticmethod
    def employees_sorted_by_salary_desc():
        employees = OrmService.get_employees_with_branches()
        return sorted(employees, key=lambda emp: float(emp.Salary), reverse=True)

    @staticmethod
    def employees_filtered_by_position(position):
        employees = OrmService.get_employees_with_branches()
        if not position or position == "Все":
            return employees
        return [emp for emp in employees if emp.Position == position]

    @staticmethod
    def operations_grouped_by_branch():
        with get_session() as session:
            operations = (
                session.query(Operation)
                .options(joinedload(Operation.branch))
                .all()
            )

        groups = defaultdict(list)
        for operation in operations:
            city = operation.branch.city if operation.branch else "Не указан"
            groups[city].append(operation)

        result = []
        for city, items in groups.items():
            total = sum(float(item.amount or 0) for item in items)
            result.append({
                "city": city,
                "count": len(items),
                "total": total,
                "avg": total / len(items) if items else 0
            })

        return sorted(result, key=lambda item: item["total"], reverse=True)

    @staticmethod
    def clients_with_large_deposits(min_amount):
        with get_session() as session:
            deposits = (
                session.query(Deposit)
                .options(joinedload(Deposit.client), joinedload(Deposit.deposit_type))
                .all()
            )

        filtered = [deposit for deposit in deposits if float(deposit.amount or 0) >= min_amount]
        return sorted(filtered, key=lambda deposit: float(deposit.amount), reverse=True)
