# Application Instructions

Adds to the root CLAUDE.md, which still applies in full.

## Routing
- Write routes as sync `def`, because the SQLAlchemy session is synchronous.
- Keep each handler to a single service call, using the `Service` and
  `EmployeeId` aliases in `routers/employees.py`.
- Set success codes with `status.HTTP_*` constants, and list 404 and 409 in
  `responses=` so that they appear in OpenAPI.
- Register new routers in `main.py`.

## Schemas and Validation
- Put fields shared by create and update in `EmployeeBase`. Keep
  `EmployeeResponse` separate from it, so request rules never apply to output.
- Express rules as reusable `Annotated` types, like `RequiredText`.
- Keep schema limits and model column sizes in step. SQLite does not enforce
  `String` lengths, so the schema is the only check.
- Salary input rejects strings and booleans. Keep `reject_non_numeric` ahead of
  `Decimal` conversion.

## Services and Database
- Services take a `Session` in the constructor, accept schemas and return
  models. They must not depend on requests, responses or status codes.
- Only services commit. `get_db` only opens and closes the session.
- For writes that can break uniqueness, check first and then commit through
  `_commit`. The check alone misses concurrent requests.
- Roll back after a failed commit before using the session again, and re-raise
  any `IntegrityError` that is not a known conflict.
- Give list queries an explicit `order_by`.
- New models inherit `Base` and must be imported when `app.main` loads, or
  startup will not create their tables.
- Do not enable `echo` on the engine: it logs salaries and emails.

## Exceptions
- Define domain exceptions in `services/exceptions.py`.
- Subclass `EmployeeConflictError` for new uniqueness conflicts; its handler
  already returns 409. Other new exception types need a handler in `main.py`.
- Return errors as `{"detail": ...}`. Keep the custom 422 handler, which makes
  NaN and infinity safe to return as JSON.

## Backward Compatibility
These break existing clients, so name them explicitly in the plan:
- Adding a required request field, or removing or renaming any request field
  (unknown fields are rejected).
- Tightening a validation rule.
- Changing a response field's name or type, or the text of an error `detail`.

## Architecture
Extend the existing modules first. Do not add repository layers, generic base
classes, async database access or new packages unless the approved plan
includes them.
