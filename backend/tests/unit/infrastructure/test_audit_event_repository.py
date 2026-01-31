"""
Unit tests for SqlAlchemyAuditEventRepository.
"""
import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from infrastructure.repositories.audit_event_repository import SqlAlchemyAuditEventRepository
from domain.entities.audit_event import AuditEvent, AuditAction, EntityType

class TestAuditEventRepository:

    def test_create_audit_event(self, db_session: Session):
        """Should save audit event."""
        repo = SqlAlchemyAuditEventRepository(db_session)
        
        event = AuditEvent(
            actor="User",
            action=AuditAction.CREATE,
            entity_type=EntityType.INCIDENT,
            entity_id=1,
            description="Created incident",
            metadata={"source": "api"}
        )
        
        saved = repo.create(event)
        assert saved.id is not None
        
        fetched = repo.get_by_id(saved.id)
        assert fetched.action == AuditAction.CREATE
        assert fetched.metadata == {"source": "api"}
        assert fetched.entity_type == EntityType.INCIDENT

    def test_get_all_filters(self, db_session):
        """Should filter audit events."""
        repo = SqlAlchemyAuditEventRepository(db_session)
        
        e1 = AuditEvent(actor="A1", action=AuditAction.CREATE, entity_type=EntityType.INCIDENT, entity_id=1, description="D1")
        e2 = AuditEvent(actor="A1", action=AuditAction.UPDATE, entity_type=EntityType.INCIDENT, entity_id=1, description="D2")
        e3 = AuditEvent(actor="A2", action=AuditAction.CREATE, entity_type=EntityType.USER, entity_id=2, description="D3")
        
        repo.create(e1)
        repo.create(e2)
        repo.create(e3)
        
        # Filter by entity type
        incidents = repo.get_all(entity_type=EntityType.INCIDENT)
        assert len(incidents) == 2
        
        # Filter by actor
        user_actions = repo.get_all(actor="A1")
        assert len(user_actions) == 2
