"""
Unit tests for AuditEvent entity.

Tests immutability and factory methods.
"""
import pytest
from dataclasses import FrozenInstanceError
from domain.entities.audit_event import AuditEvent, AuditAction, EntityType
from tests.fixtures.factories import AuditEventFactory


class TestAuditEventImmutability:
    """Test AuditEvent immutability."""
    
    def test_audit_event_is_immutable(self):
        """Should verify field cannot be modified."""
        event = AuditEventFactory.create()
        
        with pytest.raises(FrozenInstanceError):
            event.description = "New Description"


class TestAuditEventCreation:
    """Test creation and fields."""
    
    def test_create_valid_event(self):
        """Should create valid event."""
        event = AuditEventFactory.create(
            action=AuditAction.CREATE,
            entity_type=EntityType.INCIDENT,
            entity_id=1,
            description="Test Event"
        )
        
        assert event.action == AuditAction.CREATE
        assert event.entity_type == EntityType.INCIDENT
        assert event.entity_id == 1
        assert event.description == "Test Event"
        assert event.timestamp is not None
