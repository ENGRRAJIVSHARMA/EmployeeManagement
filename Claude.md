# Claude Code Project Instructions

## Project
Employee Management API using python and FastAPI.

# Architecture
- Keep API routes inside app/routers
- Keep business logic inside app/services
- Keep data models inside app/models
- Keep request and response schemas inside app/schemas
- Keep automated tests inside tests

# Coding standards
- Follow Python PEP 8 conventions
- Use type hints
- Use meaningful variable and function names
- Keep small functions and maintainable
- Validate all incoming employee data
- Handle invalid inputs appropriately

## Testing Rules
- Use pytest
- Write tests for successful and unsuccessful scenarios
- Do not remove existing tests to make implementation pass
- Run the relevant tests after implementation

## Claude Code Safety Rules
- Default to inspection and planning before editing
- Do not modify files without explicit human approval
- Do not execute destructive commands
- Do not commit changes automatically
- Explain proposed changes before implementation
- Review the git diff after implementation
- Report test results honestly

## Approval Process
Human approval is mandatory before:
1. Implementation changes
2. Accepting generated changes
3. Git commits

Never accept generated changes without tests, diff review and human approval.
