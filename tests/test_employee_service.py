from typing import Any

import pytest

from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.employee_service import EmployeeService
from app.services.exceptions import (
    DuplicateEmailError,
    EmployeeNotFoundError,
)

ASHA = {
    "name": "Asha",
    "email": "asha@example.com",
    "salary": 50000.5,
    "department": "Engineering",
}
BEN = {
    "name": "Ben",
    "email": "ben@example.com",
    "salary": 40000,
    "department": "HR",
}


def add(service: EmployeeService, details: dict[str, Any]) -> Employee:
    return service.create(EmployeeCreate(**details))


def details_of(employee: Employee) -> dict[str, Any]:
    return {field: getattr(employee, field) for field in ASHA}


def skip_first_email_check(
    service: EmployeeService, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Act as if another request took the email just after the check."""
    monkeypatch.setattr(
        service, "_ensure_email_available", lambda *args, **kwargs: None
    )


def test_create_stores_employee(service: EmployeeService) -> None:
    employee = add(service, ASHA)

    assert employee.id == 1
    assert details_of(service.get(1)) == ASHA


def test_create_rejects_duplicate_email(service: EmployeeService) -> None:
    asha = add(service, ASHA)

    with pytest.raises(DuplicateEmailError):
        add(service, {**BEN, "email": ASHA["email"]})

    assert service.list_all() == [asha]


def test_create_reports_email_taken_after_check(
    service: EmployeeService, monkeypatch: pytest.MonkeyPatch
) -> None:
    asha = add(service, ASHA)
    skip_first_email_check(service, monkeypatch)

    with pytest.raises(DuplicateEmailError):
        add(service, {**BEN, "email": ASHA["email"]})

    ben = add(service, BEN)
    assert service.list_all() == [asha, ben]


def test_get_missing_employee_raises(service: EmployeeService) -> None:
    with pytest.raises(EmployeeNotFoundError):
        service.get(1)


def test_list_all_returns_every_employee(service: EmployeeService) -> None:
    assert service.list_all() == []

    asha = add(service, ASHA)
    ben = add(service, BEN)

    assert service.list_all() == [asha, ben]


def test_update_replaces_details(service: EmployeeService) -> None:
    add(service, ASHA)
    new_details = {**BEN, "name": "Asha R", "email": "new@example.com"}

    updated = service.update(1, EmployeeUpdate(**new_details))

    assert updated.id == 1
    assert details_of(service.get(1)) == new_details


def test_update_missing_employee_raises(service: EmployeeService) -> None:
    with pytest.raises(EmployeeNotFoundError):
        service.update(1, EmployeeUpdate(**ASHA))

    assert service.list_all() == []


def test_update_rejects_email_of_another_employee(
    service: EmployeeService,
) -> None:
    add(service, ASHA)
    add(service, BEN)

    with pytest.raises(DuplicateEmailError):
        service.update(2, EmployeeUpdate(**{**BEN, "email": ASHA["email"]}))

    assert details_of(service.get(2)) == BEN


def test_update_reports_email_taken_after_check(
    service: EmployeeService, monkeypatch: pytest.MonkeyPatch
) -> None:
    add(service, ASHA)
    add(service, BEN)
    skip_first_email_check(service, monkeypatch)

    with pytest.raises(DuplicateEmailError):
        service.update(2, EmployeeUpdate(**{**BEN, "email": ASHA["email"]}))

    assert details_of(service.get(2)) == BEN


def test_delete_removes_employee(service: EmployeeService) -> None:
    add(service, ASHA)

    service.delete(1)

    assert service.list_all() == []


def test_delete_missing_employee_raises(service: EmployeeService) -> None:
    with pytest.raises(EmployeeNotFoundError):
        service.delete(1)
