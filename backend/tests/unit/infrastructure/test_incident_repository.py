"""
Unit tests for SqlAlchemyIncidentRepository.
"""
import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from infrastructure.repositories.incident_repository import SqlAlchemyIncidentRepository
from domain.entities.incident import Incident
from domain.value_objects.status import IncidentType, Severity, IncidentStatus
from domain.value_objects.location import Location

class TestIncidentRepository:

    def test_create_incident(self, db_session: Session):
        """Should save incident to database."""
        repo = SqlAlchemyIncidentRepository(db_session)
        
        incident = Incident(
            type=IncidentType.ACCIDENT,
            severity=Severity.MODERATE,
            location=Location(latitude=27.7, longitude=85.3, address="Test Loc"),
            description="Test Incident",
            reported_by="User"
        )
        
        saved = repo.create(incident)
        
        assert saved.id is not None
        assert saved.incident_number.startswith("INC-")
        
        # Verify in DB
        fetched = repo.get_by_id(saved.id)
        assert fetched is not None
        assert fetched.id == saved.id
        assert fetched.description == "Test Incident"
        assert fetched.location.latitude == 27.7

    def test_get_by_id_not_found(self, db_session: Session):
        """Should return None if incident not found."""
        repo = SqlAlchemyIncidentRepository(db_session)
        result = repo.get_by_id(999)
        assert result is None

    def test_update_incident(self, db_session: Session):
        """Should update existing incident."""
        repo = SqlAlchemyIncidentRepository(db_session)
        
        # Create
        incident = Incident(
            type=IncidentType.FIRE,
            severity=Severity.CRITICAL,
            location=Location(latitude=27.7, longitude=85.3, address="Fire Loc"),
            description="Fire Incident",
            reported_by="User"
        )
        saved = repo.create(incident)
        
        # Update
        saved.description = "Updated"
        saved.version += 1 # Simulate domain logic since we aren't using a specific transition
        
        updated = repo.update(saved)
        assert updated.description == "Updated"
        
        # Verify persistence
        fetched = repo.get_by_id(saved.id)
        assert fetched.description == "Updated"

    def test_optimistic_locking(self, db_session: Session):
        """Should raise error on version mismatch."""
        repo = SqlAlchemyIncidentRepository(db_session)
        
        incident = Incident(
            type=IncidentType.MEDICAL,
            severity=Severity.MINOR,
            location=Location(latitude=27.7, longitude=85.3, address="Med Loc"),
            description="Medical",
            reported_by="User"
        )
        saved = repo.create(incident)
        
        # Create a concurrent copy
        concurrent_copy = repo.get_by_id(saved.id)
        
        # Update first copy
        saved.version += 1
        repo.update(saved)
        
        # Try to update second copy (stale version)
        concurrent_copy.description = "Conflict"
        concurrent_copy.version += 1
        
        with pytest.raises(ValueError, match="modified by another process"):
            repo.update(concurrent_copy)
