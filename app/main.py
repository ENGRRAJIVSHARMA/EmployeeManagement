from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.routers import employees
from app.services.exceptions import (
    EmployeeConflictError,
    EmployeeNotFoundError,
)

app = FastAPI(
      title = "Employee Management API",
      description = "Employee management learning project",
      version = "1.0.0"
)

app.include_router(employees.router)


@app.exception_handler(EmployeeNotFoundError)
def handle_employee_not_found(
    request: Request, error: EmployeeNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(error)}
    )


@app.exception_handler(EmployeeConflictError)
def handle_employee_conflict(
    request: Request, error: EmployeeConflictError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT, content={"detail": str(error)}  
    )


@app.get("/health")
def health_check():
    return {"status": "healthy"}
