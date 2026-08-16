from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# ==========================================
# Database Configuration
# ==========================================

DATABASE_URL = "sqlite:///./atomcamp_ai.db"


# ==========================================
# Database Engine
# ==========================================

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)


# ==========================================
# Session
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ==========================================
# Base
# ==========================================

Base = declarative_base()


# ==========================================
# Import Models
# ==========================================

from models import User


# ==========================================
# Create Tables
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# Database Dependency
# ==========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()