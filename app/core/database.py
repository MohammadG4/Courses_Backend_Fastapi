from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. The Database URL (yours might be Postgres or MySQL instead of SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./course_app.db" 

# 2. The Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False} # Note: connect_args is only needed for SQLite
)

# 3. The SessionLocal (THIS IS WHAT YOUR APP IS LOOKING FOR)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. The Base (which you just set up)
Base = declarative_base()