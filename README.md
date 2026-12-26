# Employee Management API

## Overview
A Python-based Employee Management API built using FastAPI.

The application supports:
- Create employee
- Retrieve employee
- Retrieve all employees
- Update employee
- Delete employee
- Employee data validation
- Automated testing

Employees are stored in a SQLite database. By default this is `employees.db` in
the folder you start the server from, and it is created on first start. Set the
`DATABASE_URL` environment variable to use a different SQLite database.
The API has no authentication, so do not expose it publicly.

## Technology Stack
- Python 3
- FastAPI
- Pydantic
- SQLAlchemy
- SQLite
- Pytest
- Git
- Claude Code

## Setup

Create virtual environment:

python -m venv .venv

Activate virtual environment:

.venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

## Run Application

python -m uvicorn app.main:app --reload

## Run Tests

python -m pytest -v

## Endpoints

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| GET | `/health` | Health check | 200 | - |
| POST | `/employees` | Create an employee | 201 | 409, 422 |
| GET | `/employees` | Retrieve all employees | 200 | - |
| GET | `/employees/{employee_id}` | Retrieve one employee | 200 | 404, 422 |
| PUT | `/employees/{employee_id}` | Replace an employee's details | 200 | 404, 409, 422 |
| DELETE | `/employees/{employee_id}` | Delete an employee | 204 | 404, 422 |

Example body for `POST /employees`:

```json
{
  "name": "Asha",
  "email": "asha@example.com",
  "salary": 50000.5,
  "department": "Engineering"
}
```

`PUT` takes the same body. Leave `id` out of both, because the server generates
it and it cannot be changed. Responses include it.

## Validation Rules

All fields are required.

| Field | Rule |
|---|---|
| `name` | 1 to 100 characters after surrounding spaces are removed |
| `email` | Valid email address, unique regardless of case, stored in lowercase |
| `salary` | Number greater than 0, up to 9999999999.99, with at most 2 decimal places |
| `department` | 1 to 100 characters after surrounding spaces are removed |

In request bodies, numbers sent as strings (such as `"50000"`) and unknown fields
are rejected.

## Error Responses

| Status | Meaning |
|---|---|
| 404 | No employee has the given ID |
| 409 | The email is already in use |
| 422 | The request data is invalid; the response names each invalid field |

Example 404 response:

```json
{"detail": "Employee with ID 7 was not found."}
```

## API Documentation

With the application running, open the interactive documentation:

http://127.0.0.1:8000/docs
