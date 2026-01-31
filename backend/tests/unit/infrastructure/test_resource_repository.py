"""
Unit tests for SqlAlchemyResourceRepository.
"""
import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from infrastructure.repositories.resource_repository import SqlAlchemyResourceRepository
from domain.entities.resource import Resource
from domain.value_objects.status import ResourceType, ResourceStatus
from domain.value_objects.location import Location

class TestResourceRepository:

    def test_create_resource(self, db_session: Session):
        """Should save resource to database."""
        repo = SqlAlchemyResourceRepository(db_session)
        
        station_loc = Location(latitude=27.7, longitude=85.3, address="Station")
        resource = Resource(
            name="Police Unit 1",
            type=ResourceType.POLICE,
            status=ResourceStatus.AVAILABLE,
            station_location=station_loc,
            resource_number="POL-001"
        )
        
        saved = repo.create(resource)
        
        assert saved.id is not None
        assert saved.resource_number == "POL-001"
        
        fetched = repo.get_by_id(saved.id)
        assert fetched.name == "Police Unit 1"
        assert fetched.station_location.address == "Station"

    def test_get_all_filtering(self, db_session: Session):
        """Should filter resources by type and status."""
        repo = SqlAlchemyResourceRepository(db_session)
        
        # Create resources
        r1 = Resource(name="P1", type=ResourceType.POLICE, status=ResourceStatus.AVAILABLE, station_location=Location(27.0, 85.0, "S1"), resource_number="P1")
        r2 = Resource(name="A1", type=ResourceType.AMBULANCE, status=ResourceStatus.AVAILABLE, station_location=Location(27.0, 85.0, "S2"), resource_number="A1")
        r3 = Resource(name="P2", type=ResourceType.POLICE, status=ResourceStatus.ASSIGNED, station_location=Location(27.0, 85.0, "S1"), resource_number="P2")
        
        repo.create(r1)
        repo.create(r2)
        repo.create(r3)
        
        # Filter by type
        police = repo.get_all(resource_type=ResourceType.POLICE)
        assert len(police) == 2
        
        # Filter by status
        available = repo.get_all(status=ResourceStatus.AVAILABLE)
        assert len(available) == 2
        
        # Filter by both
        avail_police = repo.get_all(resource_type=ResourceType.POLICE, status=ResourceStatus.AVAILABLE)
        assert len(avail_police) == 1
        assert avail_police[0].name == "P1"

    def test_update_resource(self, db_session: Session):
        """Should update resource location and status."""
        repo = SqlAlchemyResourceRepository(db_session)
        
        resource = Resource(
            name="UpdateTest", 
            type=ResourceType.FIRE, 
            status=ResourceStatus.AVAILABLE, 
            station_location=Location(27.0, 85.0, "S"), 
            resource_number="F1"
        )
        saved = repo.create(resource)
        
        # Update location
        new_loc = Location(28.0, 86.0, "New Spot")
        saved.update_location(new_loc)
        saved = repo.update(saved)
        
        # Update status
        saved.transition_to(ResourceStatus.ASSIGNED)
        updated = repo.update(saved)
        
        assert updated.current_location.latitude == 28.0
        assert updated.status == ResourceStatus.ASSIGNED
        
        # Verify persistence
        fetched = repo.get_by_id(saved.id)
        assert fetched.current_location.latitude == 28.0
