import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.employee import Employee


def make_employee(email: str) -> Employee:
    return Employee(
        name="Asha", email=email, salary=50000, department="Engineering"
    )


def test_created_employee_survives_reopening_database(
    client: TestClient, engine: Engine, database_url: str
) -> None:
    body = {
        "name": "Asha",
        "email": "asha@example.com",
        "salary": 50000.75,
        "department": "Engineering",
    }
    employee_id = client.post("/employees", json=body).json()["id"]
    engine.dispose()

    reopened_engine = create_engine(database_url)
    try:
        with Session(reopened_engine) as session:
            employee = session.scalars(select(Employee)).one()
            assert employee.id == employee_id
            assert employee.name == body["name"]
            assert employee.email == body["email"]
            assert employee.salary == body["salary"]
            assert employee.department == body["department"]
    finally:
        reopened_engine.dispose()


def test_database_enforces_unique_email(session: Session) -> None:
    session.add(make_employee("asha@example.com"))
    session.commit()
    session.add(make_employee("asha@example.com"))

    with pytest.raises(IntegrityError, match="employees.email"):
        session.commit()
