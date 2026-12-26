from fastapi import FastAPI

app = FastAPI(
      title = "Employee Management API",
      description = "Employee management learning project",
      version = "1.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "healthy"}
