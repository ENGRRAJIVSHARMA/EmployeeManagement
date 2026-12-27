# Claude Code Project Instructions

## Project
Employee Management API using Python and FastAPI: a learning project providing
employee CRUD with validation, stored in SQLite. See README.md for endpoints,
validation rules and error responses.

## Technology Stack
Python 3, FastAPI, Pydantic 2, SQLAlchemy 2, SQLite, Uvicorn, pytest.
Exact versions are pinned in requirements.txt.

## Commands
Run from the repository root in PowerShell:

```powershell
python -m venv .venv                          # first time only
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload       # start the app
python -m pytest -v                           # run all tests
```

## Architecture
- `app/main.py`: app setup, exception handlers and `/health`
- `app/database.py`: engine, sessions and `DATABASE_URL`
- `app/routers`: all other API routes; no business logic or queries
- `app/services`: business logic, queries and domain exceptions
- `app/models`: SQLAlchemy data models
- `app/schemas`: Pydantic request and response schemas
- `tests`: automated tests and shared fixtures

Startup creates missing tables but does not alter existing ones. When a model
change affects an existing database, say so in the plan.

## Before Coding
1. Read the affected router, service, schema, model and tests.
2. Check README.md for documented behaviour.
3. Check `git status` for existing uncommitted work.
4. Follow existing patterns, and report any conflict between code and docs.

## Coding Standards
- Follow Python PEP 8 conventions.
- Use type hints on all functions.
- Use meaningful variable and function names.
- Keep functions small and maintainable.
- Do not reformat unrelated code.

## API Standards
- Validate all incoming employee data in schemas, and reject unknown fields in
  request bodies.
- Declare a `response_model` on routes that return employee data.
- Raise domain exceptions in services and map them to HTTP responses in
  `app/main.py`. Do not raise `HTTPException` in services.
- Use 201 for create, 204 for delete, 404 for not found, 409 for a duplicate
  email and 422 for invalid input.
- IDs are server-generated and never reused. Emails are stored in lowercase
  and are unique.
- Update README.md when API behaviour changes.

## Testing Rules
- Use pytest.
- Write tests for successful and unsuccessful scenarios.
- Use the fixtures in `tests/conftest.py`; never test against `employees.db`.
- Run the full suite after code changes and report results honestly.

## Security
- Never commit or print secrets, `.env` files or database files.
- Use SQLAlchemy expressions; never build SQL from user input.
- Do not log salaries or emails, or expose stack traces in responses.
- The API has no authentication, so do not expose it publicly.

## Forbidden Changes
- Do not remove, skip or weaken existing tests to make an implementation pass.
- Do not delete or reset `employees.db`, or run other destructive commands.

Without explicit human approval, do not:
- Change existing endpoints, status codes or response fields.
- Add, remove or upgrade dependencies.

## Approval Workflow
Human approval is mandatory before implementing changes, accepting generated
changes and making Git commits.

1. Inspect, then explain the proposed changes.
2. Wait for human approval before modifying any file.
3. Implement only what was approved.
4. Run the tests (optional for documentation-only changes), review the git
   diff and report both.
5. Wait for human acceptance. Commit only when explicitly asked.
