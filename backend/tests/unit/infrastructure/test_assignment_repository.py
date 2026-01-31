"""
Unit tests for SqlAlchemyAssignmentRepository.
"""
import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from infrastructure.repositories.assignment_repository import SqlAlchemyAssignmentRepository
from infrastructure.repositories.incident_repository import SqlAlchemyIncidentRepository
from infrastructure.repositories.resource_repository import SqlAlchemyResourceRepository
from domain.entities.assignment import Assignment
from domain.entities.incident import Incident
from domain.entities.resource import Resource
from domain.value_objects.status import IncidentType, Severity, ResourceType, ResourceStatus
from domain.value_objects.location import Location

class TestAssignmentRepository:
    
    @pytest.fixture
    def incident(self, db_session):
        repo = SqlAlchemyIncidentRepository(db_session)
        inc = Incident(type=IncidentType.ACCIDENT, severity=Severity.MODERATE, location=Location(27, 85, "L"), description="D", reported_by="U")
        return repo.create(inc)

    @pytest.fixture
    def resource(self, db_session):
        repo = SqlAlchemyResourceRepository(db_session)
        res = Resource(name="R1", type=ResourceType.POLICE, status=ResourceStatus.AVAILABLE, station_location=Location(27, 85, "S"), resource_number="R1")
        return repo.create(res)

    def test_create_assignment(self, db_session, incident, resource):
        """Should save assignment to database."""
        repo = SqlAlchemyAssignmentRepository(db_session)
        
        assignment = Assignment(
            incident_id=incident.id,
            resource_id=resource.id,
            distance_km=1.5,
            estimated_time_min=10,
            created_by="Dispatcher"
        )
        
        saved = repo.create(assignment)
        assert saved.id is not None
        assert saved.incident_id == incident.id
        
        fetched = repo.get_by_id(saved.id)
        assert fetched.distance_km == 1.5

    def test_get_by_incident(self, db_session, incident, resource):
        """Should retrieve assignments by incident."""
        repo = SqlAlchemyAssignmentRepository(db_session)
        
        assignment = Assignment(incident_id=incident.id, resource_id=resource.id)
        repo.create(assignment)
        
        assignments = repo.get_by_incident(incident.id)
        assert len(assignments) == 1
        assert assignments[0].incident_id == incident.id
