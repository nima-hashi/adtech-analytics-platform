
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    """
    Create an isolated in-memory SQLite database for each API test.

    StaticPool keeps all database sessions connected to the same
    in-memory database during the test.
    """

    # Create a temporary database that exists only in memory.
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Create a session factory connected to the test database.
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    # Create all application tables in the test database.
    Base.metadata.create_all(bind=test_engine)

    # Override FastAPI's normal database dependency.
    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Provide a test client to the individual test.
    with TestClient(app) as test_client:
        yield test_client

    # Remove the override after the test.
    app.dependency_overrides.clear()

    # Clean up the temporary database.
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
