"""
Unit tests for CreateIncidentUseCase.

Tests orchestration of incident creation and audit logging.
"""
import pytest
from unittest.mock import Mock, ANY
from datetime import datetime

from application.use_cases.create_incident import CreateIncidentUseCase, CreateIncidentRequest
from domain.entities.incident import Incident
from domain.entities.audit_event import AuditEvent
from domain.value_objects.location import Location
from domain.value_objects.status import IncidentType, Severity, IncidentStatus
from infrastructure.repositories.interfaces import IIncidentRepository, IAuditEventRepository


class TestCreateIncidentUseCase:
    """Test CreateIncidentUseCase orchestration."""
    
    @pytest.fixture
    def mock_incident_repo(self):
        return Mock(spec=IIncidentRepository)
    
    @pytest.fixture
    def mock_audit_repo(self):
        return Mock(spec=IAuditEventRepository)
    
    @pytest.fixture
    def use_case(self, mock_incident_repo, mock_audit_repo):
        return CreateIncidentUseCase(mock_incident_repo, mock_audit_repo)
    
    def test_create_incident_success(self, use_case, mock_incident_repo, mock_audit_repo):
        """Should create incident and audit event."""
        # Arrange
        location = Location(latitude=27.7, longitude=85.3, address="Test")
        request = CreateIncidentRequest(
            type=IncidentType.ACCIDENT,
            severity=Severity.MODERATE,
            location=location,
            description="Test Incident",
            reported_by="User",
            actor="User"  # Explicitly set actor for audit events
        )
        
        # Setup mock return
        mock_incident_repo.create.side_effect = lambda x: x
        
        # Act
        result = use_case.execute(request)
        
        # Assert
        assert isinstance(result, Incident)
        assert result.type == IncidentType.ACCIDENT
        assert result.severity == Severity.MODERATE
        assert result.status == IncidentStatus.REPORTED
        assert result.description == "Test Incident"
        assert result.reported_by == "User"  # Should pass now
        
        # Verify repository calls
        mock_incident_repo.create.assert_called_once()
        mock_audit_repo.create.assert_called_once()
        
        # Verify audit event
        audit_call = mock_audit_repo.create.call_args
        audit_event = audit_call[0][0]
        assert isinstance(audit_event, AuditEvent)
        assert audit_event.action.value == "create"
        assert audit_event.entity_type.value == "incident"
        assert audit_event.actor == "User"

    def test_create_incident_invalid_type(self, use_case):
        """Should raise error for invalid incident type."""
        location = Location(latitude=27.7, longitude=85.3, address="Test")
        request = CreateIncidentRequest(
            type="invalid", # Will trigger ValueError in Incident.__post_init__
            severity=Severity.MODERATE,
            location=location,
            description="Test",
            reported_by="User"
        )
        
        with pytest.raises(ValueError):
            use_case.execute(request)

    def test_create_incident_invalid_severity(self, use_case):
        """Should raise error for invalid severity."""
        location = Location(latitude=27.7, longitude=85.3, address="Test")
        request = CreateIncidentRequest(
            type=IncidentType.ACCIDENT,
            severity="invalid", # Will trigger ValueError in Incident.__post_init__
            location=location,
            description="Test",
            reported_by="User"
        )
        
        with pytest.raises(ValueError):
            use_case.execute(request)

    def test_create_incident_invalid_location(self, use_case):
        """Should propagate location validation errors."""
        request = CreateIncidentRequest(
            type=IncidentType.ACCIDENT,
            severity=Severity.MODERATE,
            location=None, 
            description="Test",
            reported_by="User"
        )
        
        with pytest.raises(ValueError, match="Incident must have a location"):
            use_case.execute(request)
