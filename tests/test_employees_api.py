import json
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response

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
ASHA_UPDATE = {
    "name": "Asha R",
    "email": "asha.r@example.com",
    "salary": 60000,
    "department": "Finance",
}
JSON_HEADERS = {"Content-Type": "application/json"}
# Each test starts with an empty database, so IDs are assigned from 1.
SAVED_ASHA = {"id": 1, **ASHA}
SAVED_BEN = {"id": 2, **BEN}

INVALID_DETAILS = [
    pytest.param("name", "", id="name-empty"),
    pytest.param("name", "   ", id="name-whitespace"),
    pytest.param("name", "a" * 101, id="name-too-long"),
    pytest.param("email", "", id="email-empty"),
    pytest.param("email", "asha.example.com", id="email-no-at"),
    pytest.param("email", "asha@", id="email-no-domain"),
    pytest.param("salary", 0, id="salary-zero"),
    pytest.param("salary", -1, id="salary-negative"),
    pytest.param("salary", "50000", id="salary-string"),
    pytest.param("salary", True, id="salary-boolean"),
    pytest.param("salary", None, id="salary-null"),
    pytest.param("salary", 100.123, id="salary-three-decimals"),
    pytest.param("salary", 10_000_000_000, id="salary-too-large"),
    pytest.param("department", "", id="department-empty"),
    pytest.param("department", "   ", id="department-whitespace"),
    pytest.param("department", "a" * 101, id="department-too-long"),
    pytest.param("id", 5, id="client-sent-id"),
    pytest.param("employee_id", 5, id="client-sent-employee-id"),
    pytest.param("age", 30, id="unknown-field"),
]


def add(client: TestClient, employee: dict[str, Any]) -> None:
    assert client.post("/employees", json=employee).status_code == 201


def assert_invalid_field(response: Response, field: str) -> None:
    assert response.status_code == 422
    assert [error["loc"][-1] for error in response.json()["detail"]] == [field]


def assert_not_found(response: Response, employee_id: int) -> None:
    assert response.status_code == 404
    assert response.json() == {
        "detail": f"Employee with ID {employee_id} was not found."
    }


# Create


def test_create_employee(client: TestClient) -> None:
    response = client.post("/employees", json=ASHA)

    assert response.status_code == 201
    assert response.json() == SAVED_ASHA
    assert client.get("/employees/1").json() == SAVED_ASHA


def test_create_generates_a_new_id_each_time(client: TestClient) -> None:
    ids = [
        client.post("/employees", json=body).json()["id"]
        for body in (ASHA, BEN)
    ]

    assert ids == [1, 2]


def test_create_normalizes_text_and_email(client: TestClient) -> None:
    response = client.post(
        "/employees",
        json={
            **ASHA,
            "name": "  Asha  ",
            "email": "Asha@Example.com",
            "department": "  Engineering  ",
        },
    )

    assert response.status_code == 201
    assert response.json() == SAVED_ASHA


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "a"),
        ("name", "a" * 100),
        ("salary", 0.01),
        ("salary", 9_999_999_999.99),
        ("department", "a"),
        ("department", "a" * 100),
    ],
)
def test_create_accepts_boundary_values(
    client: TestClient, field: str, value: Any
) -> None:
    response = client.post("/employees", json={**ASHA, field: value})

    assert response.status_code == 201
    assert response.json()[field] == value


@pytest.mark.parametrize("email", ["asha@example.com", "ASHA@example.com"])
def test_create_rejects_duplicate_email(
    client: TestClient, email: str
) -> None:
    add(client, ASHA)

    response = client.post("/employees", json={**BEN, "email": email})

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Email 'asha@example.com' is already in use."
    }
    assert client.get("/employees").json() == [SAVED_ASHA]


@pytest.mark.parametrize(("field", "value"), INVALID_DETAILS)
def test_create_rejects_invalid_field(
    client: TestClient, field: str, value: Any
) -> None:
    response = client.post("/employees", json={**ASHA, field: value})

    assert_invalid_field(response, field)
    assert client.get("/employees").json() == []


@pytest.mark.parametrize("field", ["name", "email", "salary", "department"])
def test_create_rejects_missing_field(client: TestClient, field: str) -> None:
    body = {key: value for key, value in ASHA.items() if key != field}

    assert_invalid_field(client.post("/employees", json=body), field)


@pytest.mark.parametrize("salary", ["NaN", "Infinity", "-Infinity", "1e999"])
def test_create_rejects_non_finite_salary(
    client: TestClient, salary: str
) -> None:
    # Sent as raw text because httpx refuses to encode these values.
    body = json.dumps({**ASHA, "salary": 0}).replace(
        '"salary": 0', f'"salary": {salary}'
    )

    response = client.post(
        "/employees", content=body, headers=JSON_HEADERS
    )

    assert_invalid_field(response, "salary")
    assert client.get("/employees").json() == []


def test_missing_field_is_reported_when_salary_is_nan(
    client: TestClient,
) -> None:
    response = client.post(
        "/employees", content='{"salary": NaN}', headers=JSON_HEADERS
    )

    assert response.status_code == 422
    assert {error["loc"][-1] for error in response.json()["detail"]} == {
        "name",
        "email",
        "salary",
        "department",
    }


# Retrieve


def test_get_employee(client: TestClient) -> None:
    add(client, ASHA)
    add(client, BEN)

    response = client.get("/employees/2")

    assert response.status_code == 200
    assert response.json() == SAVED_BEN


def test_get_missing_employee(client: TestClient) -> None:
    assert_not_found(client.get("/employees/7"), 7)


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
@pytest.mark.parametrize("employee_id", ["abc", "0"])
def test_invalid_path_id_is_rejected(
    client: TestClient, method: str, employee_id: str
) -> None:
    body = ASHA_UPDATE if method == "PUT" else None

    response = client.request(method, f"/employees/{employee_id}", json=body)

    assert_invalid_field(response, "employee_id")


def test_list_employees_when_empty(client: TestClient) -> None:
    response = client.get("/employees")

    assert response.status_code == 200
    assert response.json() == []


def test_list_employees(client: TestClient) -> None:
    add(client, ASHA)
    add(client, BEN)

    response = client.get("/employees")

    assert response.status_code == 200
    assert response.json() == [SAVED_ASHA, SAVED_BEN]


# Update


def test_update_employee(client: TestClient) -> None:
    add(client, ASHA)

    response = client.put("/employees/1", json=ASHA_UPDATE)

    expected = {"id": 1, **ASHA_UPDATE}
    assert response.status_code == 200
    assert response.json() == expected
    assert client.get("/employees/1").json() == expected


def test_update_can_keep_own_email(client: TestClient) -> None:
    add(client, ASHA)

    response = client.put(
        "/employees/1", json={**ASHA_UPDATE, "email": ASHA["email"]}
    )

    assert response.status_code == 200


def test_update_missing_employee(client: TestClient) -> None:
    assert_not_found(client.put("/employees/7", json=ASHA_UPDATE), 7)


def test_update_rejects_email_of_another_employee(client: TestClient) -> None:
    add(client, ASHA)
    add(client, BEN)

    response = client.put(
        "/employees/2", json={**ASHA_UPDATE, "email": ASHA["email"]}
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Email 'asha@example.com' is already in use."
    }
    assert client.get("/employees/2").json() == SAVED_BEN


@pytest.mark.parametrize(("field", "value"), INVALID_DETAILS)
def test_update_rejects_invalid_field(
    client: TestClient, field: str, value: Any
) -> None:
    add(client, ASHA)

    response = client.put("/employees/1", json={**ASHA_UPDATE, field: value})

    assert_invalid_field(response, field)
    assert client.get("/employees/1").json() == SAVED_ASHA


@pytest.mark.parametrize("field", ["name", "email", "salary", "department"])
def test_update_rejects_missing_field(client: TestClient, field: str) -> None:
    add(client, ASHA)
    body = {key: value for key, value in ASHA_UPDATE.items() if key != field}

    assert_invalid_field(client.put("/employees/1", json=body), field)


# Delete


def test_delete_employee(client: TestClient) -> None:
    add(client, ASHA)

    response = client.delete("/employees/1")

    assert response.status_code == 204
    assert response.content == b""
    assert_not_found(client.get("/employees/1"), 1)


def test_deleted_email_can_be_reused_but_id_is_not(
    client: TestClient,
) -> None:
    add(client, ASHA)
    client.delete("/employees/1")

    response = client.post("/employees", json=ASHA)

    assert response.status_code == 201
    assert response.json() == {**SAVED_ASHA, "id": 2}


def test_delete_missing_employee(client: TestClient) -> None:
    assert_not_found(client.delete("/employees/7"), 7)


def test_delete_twice(client: TestClient) -> None:
    add(client, ASHA)
    client.delete("/employees/1")

    assert_not_found(client.delete("/employees/1"), 1)
