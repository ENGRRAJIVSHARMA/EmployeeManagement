from threading import Lock

from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.exceptions import (
    DuplicateEmailError,
    DuplicateEmployeeIdError,
    EmployeeNotFoundError,
)


class EmployeeService:
    """Employee business rules backed by in-memory storage."""

    def __init__(self) -> None:
        self._employees: dict[int, Employee] = {}
        # Routes run in a thread pool, so each check-then-save must be atomic.
        self._lock = Lock()

    def create(self, data: EmployeeCreate) -> Employee:
        with self._lock:
            if data.employee_id in self._employees:
                raise DuplicateEmployeeIdError(data.employee_id)
            self._ensure_email_available(data.email, data.employee_id)
            return self._save(data.employee_id, data)

    def get(self, employee_id: int) -> Employee:
        with self._lock:
            return self._find(employee_id)

    def list_all(self) -> list[Employee]:
        with self._lock:
            return list(self._employees.values())

    def update(self, employee_id: int, data: EmployeeUpdate) -> Employee:
        with self._lock:
            self._find(employee_id)
            self._ensure_email_available(data.email, employee_id)
            return self._save(employee_id, data)

    def delete(self, employee_id: int) -> None:
        with self._lock:
            self._find(employee_id)
            del self._employees[employee_id]

    # The helpers below expect the caller to hold the lock.

    def _find(self, employee_id: int) -> Employee:
        employee = self._employees.get(employee_id)
        if employee is None:
            raise EmployeeNotFoundError(employee_id)
        return employee

    def _ensure_email_available(self, email: str, owner_id: int) -> None:
        """Raise if an employee other than owner_id uses the email."""
        for employee in self._employees.values():
            if employee.email == email and employee.employee_id != owner_id:
                raise DuplicateEmailError(email)

    def _save(
        self, employee_id: int, data: EmployeeCreate | EmployeeUpdate
    ) -> Employee:
        employee = Employee(
            employee_id=employee_id,
            name=data.name,
            email=data.email,
            age=data.age,
        )
        self._employees[employee_id] = employee
        return employee


_employee_service = EmployeeService()


def get_employee_service() -> EmployeeService:
    """Return the service instance shared by all requests."""
    return _employee_service
