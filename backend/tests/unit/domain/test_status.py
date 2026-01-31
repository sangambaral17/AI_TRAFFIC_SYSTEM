"""
Unit tests for Status enums and state machines.

Tests state transition validation, enum values, and illegal transitions.
"""
import pytest
from domain.value_objects.status import (
    IncidentStatus,
    ResourceStatus,
    IncidentType,
    Severity,
    ResourceType
)


class TestIncidentStatusEnum:
    """Test IncidentStatus enum values."""
    
    def test_all_status_values_exist(self):
        """All expected status values should be defined."""
        assert IncidentStatus.REPORTED.value == "reported"
        assert IncidentStatus.ASSIGNED.value == "assigned"
        assert IncidentStatus.RESPONDING.value == "responding"
        assert IncidentStatus.ON_SCENE.value == "on_scene"
        assert IncidentStatus.RESOLVED.value == "resolved"
    
    def test_status_count(self):
        """Should have exactly 5 status values."""
        assert len(list(IncidentStatus)) == 5


class TestIncidentStatusTransitions:
    """Test incident state machine transition validation."""
    
    def test_valid_transition_reported_to_assigned(self):
        """REPORTED → ASSIGNED should be valid."""
        # Should not raise
        IncidentStatus.validate_transition(
            IncidentStatus.REPORTED.value,
            IncidentStatus.ASSIGNED.value
        )
    
    def test_valid_transition_assigned_to_responding(self):
        """ASSIGNED → RESPONDING should be valid."""
        IncidentStatus.validate_transition(
            IncidentStatus.ASSIGNED.value,
            IncidentStatus.RESPONDING.value
        )
    
    def test_valid_transition_responding_to_on_scene(self):
        """RESPONDING → ON_SCENE should be valid."""
        IncidentStatus.validate_transition(
            IncidentStatus.RESPONDING.value,
            IncidentStatus.ON_SCENE.value
        )
    
    def test_valid_transition_on_scene_to_resolved(self):
        """ON_SCENE → RESOLVED should be valid."""
        IncidentStatus.validate_transition(
            IncidentStatus.ON_SCENE.value,
            IncidentStatus.RESOLVED.value
        )
    
    def test_invalid_transition_reported_to_resolved(self):
        """REPORTED → RESOLVED should be invalid (skipping states)."""
        with pytest.raises(ValueError, match="Invalid status transition"):
            IncidentStatus.validate_transition(
                IncidentStatus.REPORTED.value,
                IncidentStatus.RESOLVED.value
            )
    
    def test_invalid_transition_assigned_to_on_scene(self):
        """ASSIGNED → ON_SCENE should be invalid (skipping RESPONDING)."""
        with pytest.raises(ValueError, match="Invalid status transition"):
            IncidentStatus.validate_transition(
                IncidentStatus.ASSIGNED.value,
                IncidentStatus.ON_SCENE.value
            )
    
    def test_invalid_transition_backwards(self):
        """Backwards transitions should be invalid."""
        with pytest.raises(ValueError, match="Invalid status transition"):
            IncidentStatus.validate_transition(
                IncidentStatus.ON_SCENE.value,
                IncidentStatus.RESPONDING.value
            )
    
    def test_invalid_transition_from_resolved(self):
        """Cannot transition from RESOLVED (terminal state)."""
        with pytest.raises(ValueError, match="Invalid status transition"):
            IncidentStatus.validate_transition(
                IncidentStatus.RESOLVED.value,
                IncidentStatus.REPORTED.value
            )
    
    def test_can_transition_returns_true_for_valid(self):
        """can_transition should return True for valid transitions."""
        assert IncidentStatus.can_transition(
            IncidentStatus.REPORTED.value,
            IncidentStatus.ASSIGNED.value
        ) is True
    
    def test_can_transition_returns_false_for_invalid(self):
        """can_transition should return False for invalid transitions."""
        assert IncidentStatus.can_transition(
            IncidentStatus.REPORTED.value,
            IncidentStatus.RESOLVED.value
        ) is False
    
    def test_same_status_transition_is_invalid(self):
        """Transitioning to same status should be invalid."""
        with pytest.raises(ValueError, match="Invalid status transition"):
            IncidentStatus.validate_transition(
                IncidentStatus.REPORTED.value,
                IncidentStatus.REPORTED.value
            )


class TestResourceStatusEnum:
    """Test ResourceStatus enum values."""
    
    def test_all_status_values_exist(self):
        """All expected status values should be defined."""
        assert ResourceStatus.AVAILABLE.value == "available"
        assert ResourceStatus.ASSIGNED.value == "assigned"
        assert ResourceStatus.RESPONDING.value == "responding"
        assert ResourceStatus.ON_SCENE.value == "on_scene"
        assert ResourceStatus.UNAVAILABLE.value == "unavailable"
    
    def test_status_count(self):
        """Should have exactly 5 status values."""
        assert len(list(ResourceStatus)) == 5


class TestResourceStatusTransitions:
    """Test resource state machine transition validation."""
    
    def test_valid_transition_available_to_assigned(self):
        """AVAILABLE → ASSIGNED should be valid."""
        ResourceStatus.validate_transition(
            ResourceStatus.AVAILABLE.value,
            ResourceStatus.ASSIGNED.value
        )
    
    def test_valid_transition_assigned_to_responding(self):
        """ASSIGNED → RESPONDING should be valid."""
        ResourceStatus.validate_transition(
            ResourceStatus.ASSIGNED.value,
            ResourceStatus.RESPONDING.value
        )
    
    def test_valid_transition_responding_to_on_scene(self):
        """RESPONDING → ON_SCENE should be valid."""
        ResourceStatus.validate_transition(
            ResourceStatus.RESPONDING.value,
            ResourceStatus.ON_SCENE.value
        )
    
    def test_valid_transition_on_scene_to_available(self):
        """ON_SCENE → AVAILABLE should be valid (completing assignment)."""
        ResourceStatus.validate_transition(
            ResourceStatus.ON_SCENE.value,
            ResourceStatus.AVAILABLE.value
        )
    
    def test_valid_transition_available_to_unavailable(self):
        """AVAILABLE → UNAVAILABLE should be valid."""
        ResourceStatus.validate_transition(
            ResourceStatus.AVAILABLE.value,
            ResourceStatus.UNAVAILABLE.value
        )
    
    def test_valid_transition_unavailable_to_available(self):
        """UNAVAILABLE → AVAILABLE should be valid."""
        ResourceStatus.validate_transition(
            ResourceStatus.UNAVAILABLE.value,
            ResourceStatus.AVAILABLE.value
        )
    
    def test_invalid_transition_assigned_to_unavailable(self):
        """ASSIGNED → UNAVAILABLE should be invalid (must complete or cancel first)."""
        with pytest.raises(ValueError, match="Invalid status transition"):
            ResourceStatus.validate_transition(
                ResourceStatus.ASSIGNED.value,
                ResourceStatus.UNAVAILABLE.value
            )


class TestIncidentTypeEnum:
    """Test IncidentType enum."""
    
    def test_all_types_exist(self):
        """All expected incident types should be defined."""
        assert IncidentType.ACCIDENT.value == "accident"
        assert IncidentType.FIRE.value == "fire"
        assert IncidentType.MEDICAL.value == "medical"
        assert IncidentType.HAZARD.value == "hazard"
    
    def test_type_count(self):
        """Should have exactly 4 incident types."""
        assert len(list(IncidentType)) == 4


class TestSeverityEnum:
    """Test Severity enum."""
    
    def test_all_severities_exist(self):
        """All expected severity levels should be defined."""
        assert Severity.MINOR.value == "minor"
        assert Severity.MODERATE.value == "moderate"
        assert Severity.SEVERE.value == "severe"
        assert Severity.CRITICAL.value == "critical"
    
    def test_severity_count(self):
        """Should have exactly 4 severity levels."""
        assert len(list(Severity)) == 4


class TestResourceTypeEnum:
    """Test ResourceType enum."""
    
    def test_all_types_exist(self):
        """All expected resource types should be defined."""
        assert ResourceType.POLICE.value == "police"
        assert ResourceType.AMBULANCE.value == "ambulance"
        assert ResourceType.FIRE.value == "fire"
    
    def test_type_count(self):
        """Should have exactly 3 resource types."""
        assert len(list(ResourceType)) == 3
