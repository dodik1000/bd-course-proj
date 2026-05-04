from sqlalchemy import Boolean, Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class AppUser(Base):
    __tablename__ = "AppUsers"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)


class Branch(Base):
    __tablename__ = "Branches"

    branch_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30))
    manager_name: Mapped[str | None] = mapped_column(String(150))

    employees: Mapped[list["Employee"]] = relationship(back_populates="branch")
    deposits: Mapped[list["Deposit"]] = relationship(back_populates="branch")
    operations: Mapped[list["Operation"]] = relationship(back_populates="branch")


class Employee(Base):
    __tablename__ = "Employees"

    EmployeeID: Mapped[int] = mapped_column(Integer, primary_key=True)
    FirstName: Mapped[str] = mapped_column(String(50), nullable=False)
    LastName: Mapped[str] = mapped_column(String(50), nullable=False)
    MiddleName: Mapped[str | None] = mapped_column(String(50))
    Position: Mapped[str] = mapped_column(String(100), nullable=False)
    HireDate: Mapped[Date] = mapped_column(Date, nullable=False)
    Salary: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    BranchID: Mapped[int | None] = mapped_column(Integer, ForeignKey("Branches.branch_id"))

    branch: Mapped[Branch | None] = relationship(back_populates="employees")
    operations: Mapped[list["Operation"]] = relationship(back_populates="employee")

    @property
    def full_name(self):
        return f"{self.LastName} {self.FirstName}".strip()


class Client(Base):
    __tablename__ = "Clients"

    client_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    passport_num: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    phone: Mapped[str | None] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[Date] = mapped_column(Date, nullable=False)

    deposits: Mapped[list["Deposit"]] = relationship(back_populates="client")
    operations: Mapped[list["Operation"]] = relationship(back_populates="client")

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name}".strip()


class DepositType(Base):
    __tablename__ = "DepositTypes"

    type_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type_name: Mapped[str] = mapped_column(String(100), nullable=False)
    interest_rate: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    term_months: Mapped[int] = mapped_column(Integer, nullable=False)

    deposits: Mapped[list["Deposit"]] = relationship(back_populates="deposit_type")


class Deposit(Base):
    __tablename__ = "Deposits"

    deposit_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("Clients.client_id"), nullable=False)
    type_id: Mapped[int] = mapped_column(Integer, ForeignKey("DepositTypes.type_id"), nullable=False)
    branch_id: Mapped[int] = mapped_column(Integer, ForeignKey("Branches.branch_id"), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    open_date: Mapped[Date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)

    client: Mapped[Client] = relationship(back_populates="deposits")
    deposit_type: Mapped[DepositType] = relationship(back_populates="deposits")
    branch: Mapped[Branch] = relationship(back_populates="deposits")


class Operation(Base):
    __tablename__ = "Operations"

    operation_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("Clients.client_id"), nullable=False)
    employee_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("Employees.EmployeeID"))
    branch_id: Mapped[int] = mapped_column(Integer, ForeignKey("Branches.branch_id"), nullable=False)
    operation_type: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(String(300))
    operation_date: Mapped[Date] = mapped_column(Date, nullable=False)

    client: Mapped[Client] = relationship(back_populates="operations")
    employee: Mapped[Employee | None] = relationship(back_populates="operations")
    branch: Mapped[Branch] = relationship(back_populates="operations")
