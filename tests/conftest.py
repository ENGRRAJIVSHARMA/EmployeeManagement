from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from app.database import Base, get_db
from app.main import app
from app.services.employee_service import EmployeeService


@pytest.fixture
def database_url(tmp_path: Path) -> str:
    """A database file of its own for each test."""
    return f"sqlite:///{(tmp_path / 'test.db').as_posix()}"


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = create_engine(
        database_url, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with Session(engine) as session:
        yield session


@pytest.fixture
def service(session: Session) -> EmployeeService:
    return EmployeeService(session)


@pytest.fixture
def client(engine: Engine) -> Iterator[TestClient]:
    def get_test_db() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db
    # Not a context manager, so startup never touches the real database.
    yield TestClient(app)
    app.dependency_overrides.pop(get_db)
