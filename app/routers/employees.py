from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from app.models.employee import Employee
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeeUpdate,
)
from app.services.employee_service import (
    EmployeeService,
    get_employee_service,
)

router = APIRouter(prefix="/employees", tags=["employees"])

EmployeeId = Annotated[int, Path(gt=0)]
Service = Annotated[EmployeeService, Depends(get_employee_service)]

NOT_FOUND = {404: {"description": "Employee not found"}}
CONFLICT = {409: {"description": "Employee ID or email already in use"}}


@router.post(
    "",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
    responses=CONFLICT,
)
def create_employee(data: EmployeeCreate, service: Service) -> Employee:
    return service.create(data)


@router.get("", response_model=list[EmployeeResponse])
def list_employees(service: Service) -> list[Employee]:
    return service.list_all()


@router.get(
    "/{employee_id}", response_model=EmployeeResponse, responses=NOT_FOUND
)
def get_employee(employee_id: EmployeeId, service: Service) -> Employee:
    return service.get(employee_id)


@router.put(
    "/{employee_id}",
    response_model=EmployeeResponse,
    responses={**NOT_FOUND, **CONFLICT},
)
def update_employee(
    employee_id: EmployeeId, data: EmployeeUpdate, service: Service
) -> Employee:
    return service.update(employee_id, data)


@router.delete(
    "/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
)
def delete_employee(employee_id: EmployeeId, service: Service) -> None:
    service.delete(employee_id)
