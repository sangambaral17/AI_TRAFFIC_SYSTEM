"""
Unit tests for Assignment entity.

Tests lifecycle, time calculations, and invariants.
"""
import pytest
from datetime import datetime, timedelta
from domain.entities.assignment import Assignment
from tests.fixtures.factories import AssignmentFactory


class TestAssignmentCreation:
    """Test Assignment entity creation."""
    
    def test_create_valid_assignment(self):
        """Valid assignment should be created."""
        assignment = Assignment(
            incident_id=1,
            resource_id=2,
            distance_km=5.0,
            estimated_time_min=15,
            created_by="System",
            updated_by="System"
        )
        
        assert assignment.incident_id == 1
        assert assignment.resource_id == 2
        assert assignment.distance_km == 5.0
        assert assignment.estimated_time_min == 15
        assert assignment.arrived_at is None
        assert assignment.completed_at is None
        assert assignment.is_active() is True

    def test_assigned_at_defaults_to_now(self):
        """assigned_at should default to current time."""
        before = datetime.utcnow()
        assignment = Assignment(incident_id=1, resource_id=1, distance_km=1.0, estimated_time_min=5)
        after = datetime.utcnow()
        assert before <= assignment.assigned_at <= after


class TestAssignmentLifecycle:
    """Test assignment lifecycle methods."""
    
    def test_mark_arrived(self):
        """Should mark assignment as arrived."""
        assignment = AssignmentFactory.create()
        
        assignment.mark_arrived(updated_by="System")
        
        assert assignment.arrived_at is not None
        assert assignment.actual_time_min is not None
        # actual_time_min should be positive
        assert assignment.actual_time_min >= 0

    def test_mark_completed(self):
        """Should mark assignment as completed."""
        assignment = AssignmentFactory.create()
        assignment.mark_arrived(updated_by="System")
        
        assignment.mark_completed(updated_by="System")
        
        assert assignment.completed_at is not None
        assert assignment.is_active() is False

    def test_cannot_complete_before_arrival(self):
        """Should raise error if completing before arrival."""
        assignment = AssignmentFactory.create()
        
        with pytest.raises(ValueError):
            assignment.mark_completed(updated_by="System")

    def test_calculate_actual_time(self):
        """Should calculate actual travel time correctly."""
        assignment = AssignmentFactory.create()
        # Mock assigned_at to 10 mins ago
        assignment.assigned_at = datetime.utcnow() - timedelta(minutes=10)
        
        assignment.mark_arrived(updated_by="System")
        
        assert 9.9 <= assignment.actual_time_min <= 10.1
