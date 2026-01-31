"""
Pytest configuration and shared fixtures.
"""
import pytest
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from infrastructure.database.database import Base
# Import models to ensure they are registered with Base.metadata before create_all
from infrastructure.database import models


from sqlalchemy.pool import StaticPool

@pytest.fixture(scope="session")
def test_engine():
    """Create a test database engine (in-memory SQLite)."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=False
    )
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture(scope="function")
def db_session(test_engine) -> Generator[Session, None, None]:
    """
    Create a new database session for each test.
    
    Automatically rolls back after each test to ensure isolation.
    """
    connection = test_engine.connect()
    transaction = connection.begin()
    
    SessionLocal = sessionmaker(bind=connection)
    session = SessionLocal()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def sample_actor() -> str:
    """Default actor for tests."""
    return "TestUser"


@pytest.fixture
def sample_ip_address() -> str:
    """Default IP address for tests."""
    return "127.0.0.1"
