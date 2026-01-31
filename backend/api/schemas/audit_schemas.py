"""
Audit API Schemas

Request and response models for audit endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class AuditEventResponse(BaseModel):
    """Audit event response model."""
    id: int
    timestamp: datetime
    actor: str
    action: str
    entity_type: str
    entity_id: Optional[int] = None
    description: str
    before_state: Optional[Dict[str, Any]] = None
    after_state: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "timestamp": "2026-01-31T10:15:00Z",
                "actor": "System",
                "action": "create",
                "entity_type": "incident",
                "entity_id": 1,
                "description": "Created incident INC-0001: accident (severe)",
                "before_state": None,
                "after_state": {
                    "incident_number": "INC-0001",
                    "type": "accident",
                    "severity": "severe",
                    "status": "reported"
                },
                "ip_address": "192.168.1.100",
                "session_id": None,
                "metadata": None
            }
        }


class AuditEventListResponse(BaseModel):
    """List of audit events with pagination."""
    events: list[AuditEventResponse]
    total: int
    limit: int
    offset: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "events": [],
                "total": 50,
                "limit": 20,
                "offset": 0
            }
        }
