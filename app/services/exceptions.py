class EmployeeNotFoundError(Exception):
    """Raised when no employee has the requested ID."""

    def __init__(self, employee_id: int) -> None:
        super().__init__(f"Employee with ID {employee_id} was not found.")


class EmployeeConflictError(Exception):
    """Base class for violations of a uniqueness rule."""


class DuplicateEmailError(EmployeeConflictError):
    """Raised when an email belongs to another employee."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Email '{email}' is already in use.")
