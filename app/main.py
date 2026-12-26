import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app.routers import employees
from app.services.exceptions import (
    EmployeeConflictError,
    EmployeeNotFoundError,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create any missing database tables before serving requests."""
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
      title = "Employee Management API",
      description = "Employee management learning project",
      version = "1.0.0",
      lifespan = lifespan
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


@app.exception_handler(RequestValidationError)
def handle_invalid_request(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """Return FastAPI's usual 422 body, even if the input contains NaN.

    Errors repeat the invalid input, but NaN and infinity cannot be sent as
    JSON numbers, so they are returned as strings such as "NaN".
    """
    errors = json.dumps(jsonable_encoder(error.errors()))
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": json.loads(errors, parse_constant=str)},
    )


@app.get("/health")
def health_check():
    return {"status": "healthy"}
