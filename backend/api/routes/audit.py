"""
Audit Routes

Read-only access to audit log for compliance and forensics.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from infrastructure.database.database import get_db
from api.schemas.audit_schemas import AuditEventResponse, AuditEventListResponse
from api.schemas.common_schemas import ErrorResponse
from api.dependencies import get_audit_repository


router = APIRouter(prefix="/audit", tags=["Audit"])


def _map_audit_event_to_response(event) -> AuditEventResponse:
    """Map domain AuditEvent to API response."""
    return AuditEventResponse(
        id=event.id,
        timestamp=event.timestamp,
        actor=event.actor,
        action=event.action.value,
        entity_type=event.entity_type.value,
        entity_id=event.entity_id,
        description=event.description,
        before_state=event.before_state,
        after_state=event.after_state,
        ip_address=event.ip_address,
        session_id=event.session_id,
        metadata=event.metadata
    )


@router.get(
    "",
    response_model=AuditEventListResponse,
    summary="List audit events",
    description="Query audit log with optional filtering. Read-only access.",
    responses={
        200: {"description": "List of audit events"},
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_audit_events(
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    actor: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Query audit events.
    
    Query parameters:
    - entity_type: Filter by entity type (incident, resource, assignment, user)
    - entity_id: Filter by specific entity ID
    - actor: Filter by actor (who performed the action)
    - start_time: Filter by start time (ISO 8601)
    - end_time: Filter by end time (ISO 8601)
    - limit: Maximum number of results (default: 100, max: 1000)
    - offset: Number of results to skip (default: 0)
    """
    try:
        # Validate limit
        if limit > 1000:
            raise ValueError("Limit cannot exceed 1000")
        
        # Get repository
        audit_repo = get_audit_repository(db)
        
        # Query events
        events = audit_repo.get_all(
            entity_type=entity_type,
            entity_id=entity_id,
            actor=actor,
            start_time=start_time,
            end_time=end_time,
            limit=limit,
            offset=offset
        )
        
        # Get total count
        total = audit_repo.count(
            entity_type=entity_type,
            entity_id=entity_id
        )
        
        # Map to response
        return AuditEventListResponse(
            events=[_map_audit_event_to_response(e) for e in events],
            total=total,
            limit=limit,
            offset=offset
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "ValidationError", "message": str(e)}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.get(
    "/{event_id}",
    response_model=AuditEventResponse,
    summary="Get audit event by ID",
    description="Retrieve a specific audit event by its ID.",
    responses={
        200: {"description": "Audit event details"},
        404: {"model": ErrorResponse, "description": "Audit event not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_audit_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    """Get audit event by ID."""
    try:
        audit_repo = get_audit_repository(db)
        event = audit_repo.get_by_id(event_id)
        
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Audit event {event_id} not found"}
            )
        
        return _map_audit_event_to_response(event)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.get(
    "/entity/{entity_type}/{entity_id}",
    response_model=AuditEventListResponse,
    summary="Get audit trail for entity",
    description="Get complete audit trail for a specific entity (incident, resource, assignment).",
    responses={
        200: {"description": "Entity audit trail"},
        400: {"model": ErrorResponse, "description": "Invalid entity type"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_entity_audit_trail(
    entity_type: str,
    entity_id: int,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get complete audit trail for an entity.
    
    This provides a chronological history of all actions on a specific entity.
    """
    try:
        # Validate entity type
        valid_types = ['incident', 'resource', 'assignment', 'user']
        if entity_type not in valid_types:
            raise ValueError(f"Invalid entity type. Must be one of: {', '.join(valid_types)}")
        
        # Get repository
        audit_repo = get_audit_repository(db)
        
        # Query events for this entity
        events = audit_repo.get_all(
            entity_type=entity_type,
            entity_id=entity_id,
            limit=limit,
            offset=offset
        )
        
        # Get total count
        total = audit_repo.count(
            entity_type=entity_type,
            entity_id=entity_id
        )
        
        return AuditEventListResponse(
            events=[_map_audit_event_to_response(e) for e in events],
            total=total,
            limit=limit,
            offset=offset
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "ValidationError", "message": str(e)}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )
