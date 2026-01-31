"""
Domain Entity - Audit Event

Immutable audit log entry for complete traceability.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum


class AuditAction(str, Enum):
    """Valid audit action types."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    STATUS_CHANGE = "status_change"
    ASSIGN = "assign"
    UNASSIGN = "unassign"
    ARRIVE = "arrive"
    COMPLETE = "complete"


class EntityType(str, Enum):
    """Valid entity types for audit."""
    INCIDENT = "incident"
    RESOURCE = "resource"
    ASSIGNMENT = "assignment"
    USER = "user"


@dataclass(frozen=True)
class AuditEvent:
    """
    Immutable audit event for complete action traceability.
    
    Every significant action in the system creates an audit event.
    These events are append-only and never modified or deleted.
    """
    # Identity
    id: Optional[int] = None
    
    # When and who
    timestamp: datetime = field(default_factory=lambda: datetime.utcnow())
    actor: str = "System"  # User or system component
    
    # What happened
    action: AuditAction = AuditAction.CREATE
    entity_type: EntityType = EntityType.INCIDENT
    entity_id: Optional[int] = None
    
    # Details
    description: str = ""
    before_state: Optional[Dict[str, Any]] = None
    after_state: Optional[Dict[str, Any]] = None
    
    # Context
    ip_address: Optional[str] = None
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Validate audit event."""
        if not self.actor or not self.actor.strip():
            raise ValueError("Audit event must have an actor")
        
        if not self.description or not self.description.strip():
            raise ValueError("Audit event must have a description")
    
    def get_change_summary(self) -> str:
        """
        Generate human-readable summary of changes.
        
        Returns:
            Summary of what changed
        """
        if self.before_state is None or self.after_state is None:
            return self.description
        
        changes = []
        for key in self.after_state:
            if key in self.before_state:
                old_val = self.before_state[key]
                new_val = self.after_state[key]
                if old_val != new_val:
                    changes.append(f"{key}: {old_val} → {new_val}")
        
        if changes:
            return f"{self.description}. Changes: {', '.join(changes)}"
        return self.description
    
    def __str__(self) -> str:
        """String representation of audit event."""
        return (
            f"[{self.timestamp.isoformat()}] {self.actor} {self.action.value} "
            f"{self.entity_type.value} {self.entity_id or 'N/A'}: {self.description}"
        )
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return (
            f"AuditEvent(id={self.id}, action={self.action.value}, "
            f"entity={self.entity_type.value}:{self.entity_id}, "
            f"actor={self.actor})"
        )
