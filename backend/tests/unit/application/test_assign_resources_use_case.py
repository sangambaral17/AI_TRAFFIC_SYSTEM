"""
Unit tests for AssignResourcesUseCase.

Tests resource assignment orchestration.
"""
import pytest
from unittest.mock import Mock, MagicMock

from application.use_cases.assign_resources import AssignResourcesUseCase, AssignResourcesRequest
from application.services.assignment_service import AssignmentService, ResourceWithDistance
from domain.entities.incident import Incident
from domain.entities.resource import Resource
from domain.entities.assignment import Assignment
from domain.value_objects.location import Location
from domain.value_objects.status import IncidentType, Severity, ResourceType, ResourceStatus, IncidentStatus

class TestAssignResourcesUseCase:
    """Test AssignResourcesUseCase."""
    
    @pytest.fixture
    def mock_incident_repo(self):
        return Mock()
    
    @pytest.fixture
    def mock_resource_repo(self):
        return Mock()
    
    @pytest.fixture
    def mock_assignment_repo(self):
        return Mock()
    
    @pytest.fixture
    def mock_audit_repo(self):
        return Mock()
    
    @pytest.fixture
    def mock_assignment_service(self):
        return Mock(spec=AssignmentService)
    
    @pytest.fixture
    def use_case(self, mock_incident_repo, mock_resource_repo, mock_assignment_repo, mock_audit_repo, mock_assignment_service):
        return AssignResourcesUseCase(
            mock_incident_repo,
            mock_resource_repo,
            mock_assignment_repo,
            mock_audit_repo,
            mock_assignment_service
        )

    def test_assign_resources_success(self, use_case, mock_incident_repo, mock_resource_repo, mock_assignment_repo, mock_assignment_service, mock_audit_repo):
        """Should assign resources and update statuses."""
        # Arrange
        incident = Incident(
            type=IncidentType.ACCIDENT,
            severity=Severity.MODERATE,
            location=Location(latitude=27.7, longitude=85.3, address="Test"),
            description="Test Incident",
            reported_by="User",
            status=IncidentStatus.REPORTED
        )
        incident.id = 1
        mock_incident_repo.get_by_id.return_value = incident
        
        # Mock requirements
        mock_assignment_service.get_required_resources.return_value = {
            ResourceType.POLICE: 1
        }
        
        # Mock available resources
        police_resource = Resource(
            name="Police Unit 1",
            type=ResourceType.POLICE,
            status=ResourceStatus.AVAILABLE,
            station_location=Location(latitude=27.7, longitude=85.3, address="Station"),
            resource_number="POL-001"
        )
        police_resource.id = 101
        
        mock_resource_repo.get_all.return_value = [police_resource]
        
        # Mock nearest
        mock_assignment_service.find_nearest_resources.return_value = [
            ResourceWithDistance(
                resource=police_resource,
                distance_km=1.0,
                estimated_time_min=5
            )
        ]
        
        # Mock explanation
        mock_assignment_service.generate_assignment_explanation.return_value = "Assigned 1 unit"
        
        # Mock assignment creation
        mock_assignment_repo.create.side_effect = lambda x: x
        
        request = AssignResourcesRequest(incident_id=1, actor="Dispatcher")
        
        # Act
        response = use_case.execute(request)
        
        # Assert
        assert len(response.assignments) == 1
        assert response.incident.status == IncidentStatus.ASSIGNED
        assert police_resource.status == ResourceStatus.ASSIGNED
        
        # Verify calls
        mock_assignment_repo.create.assert_called_once()
        mock_audit_repo.create.assert_called() # Should be called for assignment AND incident update
        mock_incident_repo.update.assert_called_once()
        mock_resource_repo.update.assert_called_once()

    def test_assign_resources_no_resources_available(self, use_case, mock_incident_repo, mock_resource_repo, mock_assignment_service):
        """Should return warnings if no resources available."""
        # Arrange
        incident = Incident(
            type=IncidentType.ACCIDENT,
            severity=Severity.MODERATE,
            location=Location(latitude=27.7, longitude=85.3, address="Test"),
            description="Test Incident",
            reported_by="User"
        )
        incident.id = 1
        mock_incident_repo.get_by_id.return_value = incident
        
        mock_assignment_service.get_required_resources.return_value = {
            ResourceType.POLICE: 1
        }
        
        mock_resource_repo.get_all.return_value = [] # No resources
        mock_assignment_service.find_nearest_resources.return_value = []
        mock_assignment_service.generate_assignment_explanation.return_value = "No resources"
        
        request = AssignResourcesRequest(incident_id=1, actor="Dispatcher")
        
        # Act
        response = use_case.execute(request)
        
        # Assert
        assert len(response.assignments) == 0
        assert len(response.warnings) > 0
        assert "available" in response.warnings[0]
        assert incident.status == IncidentStatus.REPORTED # Should NOT change
