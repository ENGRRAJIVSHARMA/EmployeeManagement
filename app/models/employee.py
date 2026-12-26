from sqlalchemy import Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Employee(Base):
    """An employee record as held in the database."""

    __tablename__ = "employees"
    # Without this, SQLite can give a deleted employee's ID to a new one.
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    salary: Mapped[float] = mapped_column(Numeric(12, 2, asdecimal=False))
    department: Mapped[str] = mapped_column(String(100))
