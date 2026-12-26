from decimal import Decimal
from typing import Annotated, Any

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

MAX_TEXT_LENGTH = 100
SALARY_MAX_DIGITS = 12
SALARY_DECIMAL_PLACES = 2


def reject_non_numeric(value: Any) -> Any:
    """Reject strings and booleans, which Decimal would otherwise convert."""
    if isinstance(value, (str, bool)):
        raise ValueError("Input should be a number")
    return value


RequiredText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_TEXT_LENGTH
    ),
]
# Lowercased so that email uniqueness ignores case.
EmployeeEmail = Annotated[EmailStr, AfterValidator(str.lower)]
EmployeeSalary = Annotated[
    Decimal,
    Field(
        gt=0,
        max_digits=SALARY_MAX_DIGITS,
        decimal_places=SALARY_DECIMAL_PLACES,
    ),
    BeforeValidator(reject_non_numeric, json_schema_input_type=float),
]


class EmployeeBase(BaseModel):
    """Fields a client can set on both create and update."""

    model_config = ConfigDict(extra="forbid")

    name: RequiredText
    email: EmployeeEmail
    salary: EmployeeSalary
    department: RequiredText


class EmployeeCreate(EmployeeBase):
    """Request body for creating an employee."""


class EmployeeUpdate(EmployeeBase):
    """Request body for replacing an employee's details."""


class EmployeeResponse(BaseModel):
    """Employee data returned to clients."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    salary: float
    department: str
