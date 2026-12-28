# Testing Instructions

Adds to the root CLAUDE.md, which still applies in full.

## Where Tests Go
- `test_employees_api.py`: HTTP behaviour, through the `client` fixture
- `test_employee_service.py`: business rules, through the `service` fixture
- `test_database.py`: persistence and database constraints
- `test_health.py`: health check

## Conventions
- Write plain functions named `test_<action>_<expected result>`, with type
  hints. Separate setup, action and assertions with blank lines.
- Reuse each file's data (`ASHA`, `BEN`) and helpers (`add`,
  `assert_invalid_field`, `assert_not_found`). Vary data with
  `{**ASHA, "field": value}`; never mutate the shared dictionaries.
- Use `pytest.mark.parametrize` for input variations, with `pytest.param` IDs
  when the values are unclear.

## Fixtures and Database Isolation
- Each test gets its own temporary SQLite file, so IDs start at 1. Tests must
  not depend on order or on each other.
- Never use `app.database.engine` or `SessionLocal` in tests: they point to
  the real database.
- Do not write `with TestClient(app)`. It runs startup against the real
  database.
- Create a `TestClient` only in the `client` fixture. `test_health.py` is an
  exception because `/health` does not use the database.
- Clean up any `app.dependency_overrides` entry a fixture adds.

## HTTP Tests
- Use the synchronous `TestClient`, which is built on HTTPX. Do not add
  `AsyncClient` or async test plugins.
- Assert the exact status code and the response body. For 204, assert that the
  body is empty.
- For 422, check which field failed, not Pydantic's message text.
- Send NaN or infinity as raw `content=`; HTTPX will not encode them as JSON.

## Positive and Negative Cases
- Cover valid input, boundary values and each relevant failure.
- After a rejected write, assert that stored data is unchanged.
- Add invalid field values to `INVALID_DETAILS`, which covers both create and
  update.
- In service tests, expect domain exceptions with `pytest.raises`, not status
  codes.
- Use the real test database rather than mocks. Reserve `monkeypatch` for
  cases that are hard to trigger, such as an email taken after the check.

## Regression Tests
- For a bug fix, first write a test that fails because of the bug, then fix it.
- If an existing test fails, assume the code is wrong. Change the test only
  when the approved plan changes that behaviour, and say so in the report.

## Running
While working, run the affected file, for example
`python -m pytest -v tests/test_employee_service.py`. Then run the full suite.
