from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

MAX_NAME_LENGTH = 100
MIN_AGE = 18
MAX_AGE = 100

EmployeeName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_NAME_LENGTH
    ),
]
# Lowercased so that email uniqueness ignores case.
EmployeeEmail = Annotated[EmailStr, AfterValidator(str.lower)]
EmployeeAge = Annotated[int, Field(strict=True, ge=MIN_AGE, le=MAX_AGE)]


class EmployeeBase(BaseModel):
    """Fields a client can set on both create and update."""

    model_config = ConfigDict(extra="forbid")

    name: EmployeeName
    email: EmployeeEmail
    age: EmployeeAge


class EmployeeCreate(EmployeeBase):
    """Request body for creating an employee."""

    employee_id: Annotated[int, Field(strict=True, gt=0)]


class EmployeeUpdate(EmployeeBase):
    """Request body for replacing an employee's details."""


class EmployeeResponse(BaseModel):
    """Employee data returned to clients."""

    model_config = ConfigDict(from_attributes=True)

    employee_id: int
    name: str
    email: str
    age: int
