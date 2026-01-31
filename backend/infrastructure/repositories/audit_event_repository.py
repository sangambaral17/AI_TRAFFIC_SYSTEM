"""
Audit Event Repository Implementation

Maps between AuditEvent domain entities and AuditEventModel database models.
Append-only repository - no update or delete operations.
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from .interfaces import IAuditEventRepository
from infrastructure.database.models import AuditEventModel
from domain.entities.audit_event import AuditEvent, AuditAction, EntityType


class SqlAlchemyAuditEventRepository(IAuditEventRepository):
    """SQLAlchemy implementation of audit event repository (append-only)."""
    
    def __init__(self, session: Session):
        """Initialize repository with database session."""
        self.session = session
    
    def _to_entity(self, model: AuditEventModel) -> AuditEvent:
        """Convert database model to domain entity."""
        return AuditEvent(
            id=model.id,
            timestamp=model.timestamp,
            actor=model.actor,
            action=AuditAction(model.action),
            entity_type=EntityType(model.entity_type),
            entity_id=model.entity_id,
            description=model.description,
            before_state=model.before_state,
            after_state=model.after_state,
            ip_address=model.ip_address,
            session_id=model.session_id,
            metadata=model.event_metadata
        )
    
    def _to_model(self, entity: AuditEvent) -> AuditEventModel:
        """Convert domain entity to database model."""
        model = AuditEventModel()
        
        model.timestamp = entity.timestamp
        model.actor = entity.actor
        model.action = entity.action.value
        model.entity_type = entity.entity_type.value
        model.entity_id = entity.entity_id
        model.description = entity.description
        model.before_state = entity.before_state
        model.after_state = entity.after_state
        model.ip_address = entity.ip_address
        model.session_id = entity.session_id
        model.event_metadata = entity.metadata
        
        return model
    
    def create(self, event: AuditEvent) -> AuditEvent:
        """Create a new audit event (append-only)."""
        model = self._to_model(event)
        self.session.add(model)
        self.session.flush()
        
        event = AuditEvent(
            id=model.id,
            timestamp=event.timestamp,
            actor=event.actor,
            action=event.action,
            entity_type=event.entity_type,
            entity_id=event.entity_id,
            description=event.description,
            before_state=event.before_state,
            after_state=event.after_state,
            ip_address=event.ip_address,
            session_id=event.session_id,
            metadata=event.metadata
        )
        
        return event
    
    def get_by_id(self, event_id: int) -> Optional[AuditEvent]:
        """Get audit event by ID."""
        model = self.session.query(AuditEventModel).filter(
            AuditEventModel.id == event_id
        ).first()
        
        return self._to_entity(model) if model else None
    
    def get_all(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        actor: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AuditEvent]:
        """Get audit events with optional filtering."""
        query = self.session.query(AuditEventModel)
        
        if entity_type:
            query = query.filter(AuditEventModel.entity_type == entity_type)
        
        if entity_id is not None:
            query = query.filter(AuditEventModel.entity_id == entity_id)
        
        if actor:
            query = query.filter(AuditEventModel.actor == actor)
        
        if start_time:
            query = query.filter(AuditEventModel.timestamp >= start_time)
        
        if end_time:
            query = query.filter(AuditEventModel.timestamp <= end_time)
        
        query = query.order_by(AuditEventModel.timestamp.desc())
        query = query.limit(limit).offset(offset)
        
        models = query.all()
        return [self._to_entity(model) for model in models]
    
    def count(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None
    ) -> int:
        """Count audit events."""
        query = self.session.query(func.count(AuditEventModel.id))
        
        if entity_type:
            query = query.filter(AuditEventModel.entity_type == entity_type)
        
        if entity_id is not None:
            query = query.filter(AuditEventModel.entity_id == entity_id)
        
        return query.scalar()
