"""
Unit tests for Resource entity.

Tests status transitions, location updates, and business logic.
"""
import pytest
from domain.entities.resource import Resource
from domain.value_objects.location import Location
from domain.value_objects.status import ResourceStatus, ResourceType
from tests.fixtures.factories import ResourceFactory, LocationFactory


class TestResourceCreation:
    """Test Resource entity creation."""
    
    def test_create_valid_resource(self):
        """Valid resource should be created successfully."""
        location = LocationFactory.create()
        resource = Resource(
            resource_number="RES-001",
            type=ResourceType.POLICE,
            name="Patrol Unit 1",
            status=ResourceStatus.AVAILABLE,
            station_location=location,
            current_location=location,
            capabilities="Patrol, First Aid",
            contact_number="1234567890"
        )
        
        assert resource.resource_number == "RES-001"
        assert resource.type == ResourceType.POLICE
        assert resource.name == "Patrol Unit 1"
        assert resource.status == ResourceStatus.AVAILABLE
        assert resource.station_location == location
        assert resource.current_location == location
        assert resource.capabilities == "Patrol, First Aid"
    
    def test_create_with_defaults(self):
        """Should create with default values where applicable."""
        resource = ResourceFactory.create(current_location=None)
        
        # Factory handles defaults, checking entity behavior for explicit None if allowed?
        # Entity definition says current_location is field.
        # Let's check if Factory sets it.
        # Factory sets current_location = station_location if None.
        
        assert resource.current_location is not None
        assert resource.current_location == resource.station_location


class TestResourceLocationUpdates:
    """Test location management."""
    
    def test_update_location(self):
        """Should update current location."""
        resource = ResourceFactory.create()
        new_location = LocationFactory.create(latitude=28.0, longitude=84.0)
        
        resource.update_location(new_location, updated_by="System")
        
        assert resource.current_location == new_location
        assert resource.version == 2
    
    def test_distance_to(self):
        """Should calculate distance from current location."""
        loc1 = LocationFactory.create(latitude=0, longitude=0)
        loc2 = LocationFactory.create(latitude=1, longitude=0) # ~111km
        
        resource = ResourceFactory.create(current_location=loc1)
        
        distance = resource.distance_to(loc2)
        assert 110 < distance < 112


class TestResourceStateTransitions:
    """Test resource status transitions."""
    
    def test_assign_resource(self):
        """Should transition from AVAILABLE to ASSIGNED."""
        resource = ResourceFactory.create(status=ResourceStatus.AVAILABLE)
        
        resource.assign(updated_by="System")
        
        assert resource.status == ResourceStatus.ASSIGNED
    
    def test_assign_unavailable_resource_raises_error(self):
        """Cannot assign UNAVAILABLE resource."""
        resource = ResourceFactory.create(status=ResourceStatus.UNAVAILABLE)
        
        with pytest.raises(ValueError):
            resource.assign(updated_by="System")
        
    def test_transition_to_responding(self):
        """Should transition ASSIGNED -> RESPONDING."""
        resource = ResourceFactory.create(status=ResourceStatus.ASSIGNED)
        resource.transition_to(ResourceStatus.RESPONDING, updated_by="System")
        assert resource.status == ResourceStatus.RESPONDING

    def test_transition_to_on_scene(self):
        """Should transition RESPONDING -> ON_SCENE."""
        resource = ResourceFactory.create(status=ResourceStatus.RESPONDING)
        resource.transition_to(ResourceStatus.ON_SCENE, updated_by="System")
        assert resource.status == ResourceStatus.ON_SCENE

    def test_make_available(self):
        """Should transition to AVAILABLE and return to station? No, just status change."""
        resource = ResourceFactory.create(status=ResourceStatus.ON_SCENE)
        resource.make_available(updated_by="System")
        assert resource.status == ResourceStatus.AVAILABLE

    def test_make_unavailable(self):
        """Should transition to UNAVAILABLE."""
        resource = ResourceFactory.create(status=ResourceStatus.AVAILABLE)
        resource.make_unavailable(updated_by="System")
        assert resource.status == ResourceStatus.UNAVAILABLE

    def test_invalid_transition(self):
        """Should raise error on invalid transition."""
        resource = ResourceFactory.create(status=ResourceStatus.AVAILABLE)
        # AVAILABLE -> ON_SCENE is invalid
        with pytest.raises(ValueError):
             resource.transition_to(ResourceStatus.ON_SCENE, updated_by="System")

