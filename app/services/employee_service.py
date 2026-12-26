from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.exceptions import (
    DuplicateEmailError,
    EmployeeNotFoundError,
)


class EmployeeService:
    """Employee business rules backed by the database."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: EmployeeCreate) -> Employee:
        self._ensure_email_available(data.email)
        employee = Employee(**data.model_dump())
        self._session.add(employee)
        self._commit(data.email)
        return employee

    def get(self, employee_id: int) -> Employee:
        employee = self._session.get(Employee, employee_id)
        if employee is None:
            raise EmployeeNotFoundError(employee_id)
        return employee

    def list_all(self) -> list[Employee]:
        return list(
            self._session.scalars(select(Employee).order_by(Employee.id))
        )

    def update(self, employee_id: int, data: EmployeeUpdate) -> Employee:
        employee = self.get(employee_id)
        self._ensure_email_available(data.email, owner_id=employee_id)
        for field, value in data.model_dump().items():
            setattr(employee, field, value)
        self._commit(data.email, owner_id=employee_id)
        return employee

    def delete(self, employee_id: int) -> None:
        self._session.delete(self.get(employee_id))
        self._session.commit()

    def _is_email_taken(self, email: str, owner_id: int | None) -> bool:
        """Check whether an employee other than owner_id uses the email."""
        holder_id = self._session.scalar(
            select(Employee.id).where(Employee.email == email)
        )
        return holder_id is not None and holder_id != owner_id

    def _ensure_email_available(
        self, email: str, owner_id: int | None = None
    ) -> None:
        if self._is_email_taken(email, owner_id):
            raise DuplicateEmailError(email)

    def _commit(self, email: str, owner_id: int | None = None) -> None:
        """Commit, reporting an email taken since it was last checked."""
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            if self._is_email_taken(email, owner_id):
                raise DuplicateEmailError(email) from error
            raise


def get_employee_service(
    session: Annotated[Session, Depends(get_db)],
) -> EmployeeService:
    """Return a service that uses the current request's session."""
    return EmployeeService(session)
