# Claude Code Project Instructions

## Project
Employee Management API: a learning project providing employee CRUD with
validation, stored in SQLite. See README.md for endpoints, validation rules and
error responses.

Stack: Python 3, FastAPI, Pydantic 2, SQLAlchemy 2, SQLite, Uvicorn, pytest.
Direct dependencies are pinned in requirements.txt.

## Commands
Run from the repository root in PowerShell:

```powershell
python -m venv .venv                          # first time only
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload       # start the app
python -m pytest -v                           # run all tests
python -m pytest -v tests/test_employees_api.py::test_create_employee  # one test
```

With the app running: Swagger UI is at http://127.0.0.1:8000/docs and OpenAPI
JSON at http://127.0.0.1:8000/openapi.json.

## Architecture
Request flow: router → schema validation → service → SQLAlchemy session → SQLite.

- `app/main.py`: app setup, router registration, exception handlers, `/health`
- `app/database.py`: engine, sessions, `get_db` and `DATABASE_URL`
- `app/routers`: all other API routes; no business logic or queries
- `app/schemas`: Pydantic request and response schemas
- `app/services`: business logic, queries, commits and domain exceptions
- `app/models`: SQLAlchemy data models
- `tests`: automated tests and shared fixtures

Dependencies are injected with `Depends`: `get_db` supplies the session to
`get_employee_service`, which supplies the service to the router.

## Before Coding
1. Read the affected router, service, schema, model and tests.
2. Check README.md for documented behaviour.
3. Check `git status` for existing uncommitted work.
4. Follow existing patterns, and report any conflict between code and docs.

## Coding Standards
- Follow PEP 8 and use type hints on all functions.
- Use descriptive names, and keep each function to one responsibility.
- Do not reformat or refactor unrelated code.

## API Standards
- Validate all incoming employee data in schemas, and reject unknown fields in
  request bodies.
- Declare a `response_model` on routes that return employee data.
- Raise domain exceptions in services and map them to HTTP responses in
  `app/main.py`. Do not raise `HTTPException` in services.
- Use 201 for create, 204 for delete, 404 for not found, 409 for a duplicate
  email and 422 for invalid input.
- Update README.md when API behaviour changes.

## Database Conventions
- Use SQLAlchemy expressions; never build SQL from user input.
- IDs are server-generated and never reused. Emails are stored in lowercase and
  are unique.
- Enforce uniqueness with a database constraint, and convert the resulting
  `IntegrityError` to a domain exception in the service.
- `DATABASE_URL` supports SQLite only.
- Startup creates missing tables but does not alter existing ones, and there is
  no migration tool. When a model change affects an existing database, say so
  in the plan.

## Testing Rules
- Cover success and each relevant failure (404, 409, 422) for every behaviour
  change. Test business rules at service level and HTTP behaviour at API level.
- Use the fixtures in `tests/conftest.py`; never test against `employees.db`.
- Run the full suite after code changes and report results honestly.

## Security
- Never commit or print secrets, `.env` files or database files.
- Do not log salaries or emails, or expose stack traces in responses.
- The API has no authentication, so do not expose it publicly.

## Forbidden Changes
Never:
- Remove, skip or weaken existing tests to make an implementation pass.
- Delete or reset `employees.db`, or run other destructive commands, such as
  `git reset --hard` or `git clean`.

Only when the approved plan names the change explicitly:
- Change existing endpoints, status codes or response fields.
- Add, remove or upgrade dependencies.
- Change the database technology or schema.
- Edit any CLAUDE.md file.

## Approval and Git Workflow
Human approval is mandatory before implementing changes, accepting generated
changes and making Git commits.

1. Inspect, then explain the proposed changes.
2. Wait for human approval before modifying any file.
3. Implement only what was approved.
4. Run the tests (optional for documentation-only changes), review the git
   diff and report both.
5. Wait for human acceptance. Commit only when explicitly asked.

When committing, stage only the approved files and use a message that describes
the change. Do not push or rewrite history unless explicitly asked.
