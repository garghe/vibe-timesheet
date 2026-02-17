from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime, date

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    is_admin: bool = False
    max_working_hours: int = 8

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Project Schemas
class ProjectBase(BaseModel):
    title: str
    description: Optional[str] = None
    is_active: bool = True

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: int

    class Config:
        from_attributes = True

# Time Entry Schemas
class TimeEntryBase(BaseModel):
    project_id: int
    date: date
    hours: int
    description: Optional[str] = None

class TimeEntryCreate(TimeEntryBase):
    pass

class TimeEntryUpdate(BaseModel):
    project_id: Optional[int] = None
    hours: Optional[int] = None
    description: Optional[str] = None

class TimeEntry(TimeEntryBase):
    id: int
    user_id: int
    status: str  # draft, submitted, locked

    class Config:
        from_attributes = True

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
