"""
Unit tests for AssignmentService.

Tests resource selection and distance calculation logic.
"""
import pytest
from unittest.mock import Mock

from application.services.assignment_service import AssignmentService, ResourceWithDistance
from domain.entities.resource import Resource
from domain.entities.incident import Incident
from domain.value_objects.location import Location
from domain.value_objects.status import IncidentType, Severity, ResourceType, ResourceStatus

class TestAssignmentService:
    """Test AssignmentService domain service."""
    
    @pytest.fixture
    def police_resource(self):
        return Resource(
            name="Police Unit 1",
            type=ResourceType.POLICE,
            status=ResourceStatus.AVAILABLE,
            station_location=Location(latitude=27.7, longitude=85.3, address="Station"),
            resource_number="POL-001"
        )
    
    @pytest.fixture
    def incident_location(self):
        return Location(latitude=27.71, longitude=85.31, address="Incident Site")

    def test_get_required_resources_accident_moderate(self):
        """Should return correct requirements for moderate accident."""
        reqs = AssignmentService.get_required_resources(
            IncidentType.ACCIDENT,
            Severity.MODERATE
        )
        assert reqs[ResourceType.POLICE] == 1
        assert reqs[ResourceType.AMBULANCE] == 1
        assert reqs[ResourceType.FIRE] == 0

    def test_get_required_resources_fire_critical(self):
        """Should return correct requirements for critical fire."""
        reqs = AssignmentService.get_required_resources(
            IncidentType.FIRE,
            Severity.CRITICAL
        )
        assert reqs[ResourceType.POLICE] == 2
        assert reqs[ResourceType.AMBULANCE] == 2
        assert reqs[ResourceType.FIRE] == 3

    def test_estimate_travel_time(self):
        """Should calculate travel time based on speed and dispatch time."""
        # 10 km at 20km/h = 0.5 hours = 30 mins
        # + 2 mins dispatch = 32 mins
        time = AssignmentService.estimate_travel_time(10.0)
        assert time == 32

    def test_estimate_travel_time_minimum(self):
        """Should respect minimum response time."""
        # 0 km = 2 mins < 3 mins minimum
        time = AssignmentService.estimate_travel_time(0.0)
        assert time == 3

    def test_find_nearest_resources(self, police_resource, incident_location):
        """Should find and sort resources by distance."""
        # Create a farther resource
        far_resource = Resource(
            name="Police Unit 2",
            type=ResourceType.POLICE,
            status=ResourceStatus.AVAILABLE,
            station_location=Location(latitude=27.8, longitude=85.4, address="Far Station"),
            resource_number="POL-002"
        )
        
        resources = [far_resource, police_resource]
        
        nearest = AssignmentService.find_nearest_resources(
            resources,
            incident_location,
            count=2
        )
        
        assert len(nearest) == 2
        assert nearest[0].resource == police_resource
        assert nearest[1].resource == far_resource
        assert nearest[0].distance_km < nearest[1].distance_km

    def test_find_nearest_resources_empty(self, incident_location):
        """Should return empty list if no resources available."""
        nearest = AssignmentService.find_nearest_resources(
            [],
            incident_location,
            count=1
        )
        assert nearest == []
