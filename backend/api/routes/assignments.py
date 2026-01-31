"""
Assignment Routes

Thin orchestration layer for assignment endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from ...infrastructure.database.database import get_db
from ...application.use_cases.assign_resources import (
    AssignResourcesRequest,
    AssignResourcesUseCase
)
from ..schemas.assignment_schemas import (
    AssignmentResponse,
    AssignmentListResponse,
    AssignResourcesResponse,
    AssignmentArrivalRequest,
    AssignmentCompletionRequest
)
from ..schemas.common_schemas import ErrorResponse
from ..dependencies import (
    get_assign_resources_use_case,
    get_assignment_repository,
    get_audit_repository
)
from ...domain.entities.audit_event import AuditEvent, AuditAction, EntityType


router = APIRouter(prefix="/assignments", tags=["Assignments"])


def _map_assignment_to_response(assignment) -> AssignmentResponse:
    """Map domain Assignment entity to API response."""
    return AssignmentResponse(
        id=assignment.id,
        incident_id=assignment.incident_id,
        resource_id=assignment.resource_id,
        assigned_at=assignment.assigned_at,
        arrived_at=assignment.arrived_at,
        completed_at=assignment.completed_at,
        distance_km=assignment.distance_km,
        estimated_time_min=assignment.estimated_time_min,
        actual_time_min=assignment.actual_time_min,
        created_by=assignment.created_by,
        updated_by=assignment.updated_by,
        version=assignment.version
    )


@router.post(
    "/auto-assign/{incident_id}",
    response_model=AssignResourcesResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Auto-assign resources to incident",
    description="Automatically assign appropriate resources to an incident based on type and severity.",
    responses={
        201: {"description": "Resources assigned successfully"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        404: {"model": ErrorResponse, "description": "Incident not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def auto_assign_resources(
    incident_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Automatically assign resources to an incident.
    
    Uses the AssignResourcesUseCase which:
    1. Determines required resources based on incident type/severity
    2. Finds nearest available resources
    3. Creates assignments
    4. Updates incident and resource statuses
    5. Creates audit events
    """
    try:
        # Get use case
        use_case = get_assign_resources_use_case(db)
        
        # Create request
        use_case_request = AssignResourcesRequest(
            incident_id=incident_id,
            actor="System"  # TODO: Get from auth context
        )
        
        # Execute
        result = use_case.execute(use_case_request)
        
        # Commit
        db.commit()
        
        # Map to response
        return AssignResourcesResponse(
            incident_id=result.incident.id,
            assignments=[_map_assignment_to_response(a) for a in result.assignments],
            explanation=result.explanation,
            warnings=result.warnings
        )
        
    except ValueError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "ValidationError", "message": str(e)}
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.get(
    "/incident/{incident_id}",
    response_model=AssignmentListResponse,
    summary="Get assignments for incident",
    description="Retrieve all assignments for a specific incident.",
    responses={
        200: {"description": "List of assignments"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_incident_assignments(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Get all assignments for an incident."""
    try:
        assignment_repo = get_assignment_repository(db)
        assignments = assignment_repo.get_by_incident(incident_id)
        
        return AssignmentListResponse(
            assignments=[_map_assignment_to_response(a) for a in assignments],
            total=len(assignments)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.get(
    "/resource/{resource_id}",
    response_model=AssignmentListResponse,
    summary="Get assignments for resource",
    description="Retrieve all assignments for a specific resource.",
    responses={
        200: {"description": "List of assignments"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_resource_assignments(
    resource_id: int,
    db: Session = Depends(get_db)
):
    """Get all assignments for a resource."""
    try:
        assignment_repo = get_assignment_repository(db)
        assignments = assignment_repo.get_by_resource(resource_id)
        
        return AssignmentListResponse(
            assignments=[_map_assignment_to_response(a) for a in assignments],
            total=len(assignments)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.patch(
    "/{assignment_id}/arrive",
    response_model=AssignmentResponse,
    summary="Mark assignment as arrived",
    description="Mark that a resource has arrived at the incident scene.",
    responses={
        200: {"description": "Assignment updated successfully"},
        404: {"model": ErrorResponse, "description": "Assignment not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def mark_arrived(
    assignment_id: int,
    request_data: AssignmentArrivalRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """Mark assignment as arrived."""
    try:
        assignment_repo = get_assignment_repository(db)
        audit_repo = get_audit_repository(db)
        
        assignment = assignment_repo.get_by_id(assignment_id)
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Assignment {assignment_id} not found"}
            )
        
        # Mark arrived (domain logic validates)
        assignment.mark_arrived(updated_by="System")
        
        # Persist
        assignment = assignment_repo.update(assignment)
        
        # Audit
        audit_event = AuditEvent(
            actor="System",
            action=AuditAction.ARRIVE,
            entity_type=EntityType.ASSIGNMENT,
            entity_id=assignment.id,
            description=f"Resource arrived at incident (Assignment {assignment_id})",
            after_state={
                "arrived_at": assignment.arrived_at.isoformat() if assignment.arrived_at else None,
                "actual_time_min": assignment.actual_time_min
            },
            ip_address=request.client.host if request.client else None
        )
        audit_repo.create(audit_event)
        
        db.commit()
        return _map_assignment_to_response(assignment)
        
    except ValueError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "ValidationError", "message": str(e)}
        )
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.patch(
    "/{assignment_id}/complete",
    response_model=AssignmentResponse,
    summary="Mark assignment as completed",
    description="Mark that an assignment has been completed.",
    responses={
        200: {"description": "Assignment updated successfully"},
        404: {"model": ErrorResponse, "description": "Assignment not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def mark_completed(
    assignment_id: int,
    request_data: AssignmentCompletionRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """Mark assignment as completed."""
    try:
        assignment_repo = get_assignment_repository(db)
        audit_repo = get_audit_repository(db)
        
        assignment = assignment_repo.get_by_id(assignment_id)
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Assignment {assignment_id} not found"}
            )
        
        # Mark completed (domain logic validates)
        assignment.mark_completed(updated_by="System")
        
        # Persist
        assignment = assignment_repo.update(assignment)
        
        # Audit
        audit_event = AuditEvent(
            actor="System",
            action=AuditAction.COMPLETE,
            entity_type=EntityType.ASSIGNMENT,
            entity_id=assignment.id,
            description=f"Assignment {assignment_id} completed",
            after_state={
                "completed_at": assignment.completed_at.isoformat() if assignment.completed_at else None
            },
            ip_address=request.client.host if request.client else None
        )
        audit_repo.create(audit_event)
        
        db.commit()
        return _map_assignment_to_response(assignment)
        
    except ValueError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "ValidationError", "message": str(e)}
        )
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )
