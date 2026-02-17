from fastapi import FastAPI
from .database import engine, Base
from .routers import auth, users, projects, time_entries, reports

# Create tables automatically on startup (for now, until Alembic is set up)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Time Tracker API")

# Include routers (commented out until they are created to avoiding import errors)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(time_entries.router)
app.include_router(reports.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Time Tracker API"}
