import pytest

from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.employee_service import EmployeeService
from app.services.exceptions import (
    DuplicateEmailError,
    DuplicateEmployeeIdError,
    EmployeeNotFoundError,
)

ASHA = Employee(employee_id=1, name="Asha", email="asha@example.com", age=30)
BEN = Employee(employee_id=2, name="Ben", email="ben@example.com", age=40)


def add(service: EmployeeService, employee: Employee) -> Employee:
    return service.create(
        EmployeeCreate(
            employee_id=employee.employee_id,
            name=employee.name,
            email=employee.email,
            age=employee.age,
        )
    )


def test_create_stores_employee(service: EmployeeService) -> None:
    assert add(service, ASHA) == ASHA
    assert service.get(1) == ASHA


def test_create_rejects_duplicate_id(service: EmployeeService) -> None:
    add(service, ASHA)
    duplicate = Employee(1, "Other", "other@example.com", 25)

    with pytest.raises(DuplicateEmployeeIdError):
        add(service, duplicate)

    assert service.list_all() == [ASHA]


def test_create_rejects_duplicate_email(service: EmployeeService) -> None:
    add(service, ASHA)
    duplicate = Employee(2, "Other", ASHA.email, 25)

    with pytest.raises(DuplicateEmailError):
        add(service, duplicate)

    assert service.list_all() == [ASHA]


def test_create_reports_duplicate_id_before_email(
    service: EmployeeService,
) -> None:
    add(service, ASHA)

    with pytest.raises(DuplicateEmployeeIdError):
        add(service, ASHA)


def test_get_missing_employee_raises(service: EmployeeService) -> None:
    with pytest.raises(EmployeeNotFoundError):
        service.get(1)


def test_list_all_returns_every_employee(service: EmployeeService) -> None:
    assert service.list_all() == []

    add(service, ASHA)
    add(service, BEN)

    assert service.list_all() == [ASHA, BEN]


def test_update_replaces_details(service: EmployeeService) -> None:
    add(service, ASHA)

    updated = service.update(
        1, EmployeeUpdate(name="Asha R", email="new@example.com", age=31)
    )

    assert updated == Employee(1, "Asha R", "new@example.com", 31)
    assert service.get(1) == updated


def test_update_missing_employee_raises(service: EmployeeService) -> None:
    with pytest.raises(EmployeeNotFoundError):
        service.update(
            1, EmployeeUpdate(name="Asha", email=ASHA.email, age=30)
        )

    assert service.list_all() == []


def test_update_rejects_email_of_another_employee(
    service: EmployeeService,
) -> None:
    add(service, ASHA)
    add(service, BEN)

    with pytest.raises(DuplicateEmailError):
        service.update(
            2, EmployeeUpdate(name="Changed", email=ASHA.email, age=41)
        )

    assert service.get(2) == BEN


def test_delete_removes_employee(service: EmployeeService) -> None:
    add(service, ASHA)

    service.delete(1)

    assert service.list_all() == []


def test_delete_missing_employee_raises(service: EmployeeService) -> None:
    with pytest.raises(EmployeeNotFoundError):
        service.delete(1)
