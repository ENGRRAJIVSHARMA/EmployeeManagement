# Employee Management API

## Overview
A Python-based Employee Management API built using FastAPI.

The application will support:
- Create employee
- Retrieve employee
- Retrieve all employees
- Update employee
- Delete employee
- Employee data validation
- Automated testing

## Technology Stack
- Python 3
- FastAPI
- Pydantic
- Pytest
- Git
- Claude Code

## Setup

Create virtual environment:

python -m venv .venv

Activate virtual environment:

.venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

## Run Application

python -m uvicorn app.main:app --reload

## Run Tests

python -m pytest -v

## API Documentation

http://127.0.0.1:8000/docs
