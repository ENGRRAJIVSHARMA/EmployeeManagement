from dataclasses import dataclass


@dataclass(frozen=True)
class Employee:
    """An employee record as held in storage."""

    employee_id: int
    name: str
    email: str
    age: int
