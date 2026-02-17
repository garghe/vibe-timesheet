from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Ensure the data directory exists
os.makedirs("/data", exist_ok=True)

# Use a persistent path for K8s PVC or local development
SLASH = "/"
DB_PATH = os.getenv("DB_PATH", f"/data/time_tracker.db") 
SQLALCHEMY_DATABASE_URL = f"sqlite://{SLASH}{DB_PATH}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
