from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.employee_service import (
    EmployeeService,
    get_employee_service,
)


@pytest.fixture
def service() -> EmployeeService:
    """An empty service, so that tests do not share data."""
    return EmployeeService()


@pytest.fixture
def client(service: EmployeeService) -> Iterator[TestClient]:
    app.dependency_overrides[get_employee_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.pop(get_employee_service)
