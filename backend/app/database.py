
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# SQLite database file.
# It will be created automatically when the application starts.
DATABASE_URL = "sqlite:///./adtech.db"

# Create the database engine.
# check_same_thread=False allows FastAPI to use SQLite across threads.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create a session factory.
# Each API request will get its own database session.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class for all our database models.
class Base(DeclarativeBase):
    pass


# Dependency used by FastAPI endpoints.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
