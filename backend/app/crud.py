from sqlalchemy.orm import Session
from . import models, schemas
from datetime import date

# User CRUD
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        email=user.email,
        is_admin=user.is_admin,
        max_working_hours=user.max_working_hours
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Project CRUD
def get_projects(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Project).offset(skip).limit(limit).all()

def create_project(db: Session, project: schemas.ProjectCreate):
    db_project = models.Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

# Time Entry CRUD
def get_time_entries(db: Session, user_id: int, start_date: date, end_date: date):
    return db.query(models.TimeEntry).filter(
        models.TimeEntry.user_id == user_id,
        models.TimeEntry.date >= start_date,
        models.TimeEntry.date <= end_date
    ).all()

def create_time_entry(db: Session, entry: schemas.TimeEntryCreate, user_id: int):
    # Check max hours constraint logic should be in service layer or router, 
    # but strictly checking db constraints here.
    db_entry = models.TimeEntry(**entry.dict(), user_id=user_id)
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry

def update_time_entry(db: Session, entry_id: int, entry: schemas.TimeEntryUpdate):
    db_entry = db.query(models.TimeEntry).filter(models.TimeEntry.id == entry_id).first()
    if not db_entry:
        return None
    
    update_data = entry.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_entry, key, value)
    
    db.commit()
    db.refresh(db_entry)
    return db_entry
