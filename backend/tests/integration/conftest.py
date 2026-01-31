"""
Integration test configuration and fixtures.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from infrastructure.database.database import get_db, Base
from tests.conftest import test_engine, db_session

@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    """
    Test client with database dependency override.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass # Session is closed by db_session fixture
            
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
        
    app.dependency_overrides.clear()
