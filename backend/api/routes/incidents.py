"""
Incident Routes

Thin orchestration layer for incident endpoints.
All business logic delegated to use cases.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Optional

from ...infrastructure.database.database import get_db
from ...domain.value_objects.location import Location
from ...domain.value_objects.status import IncidentType, Severity, IncidentStatus
from ...application.use_cases.create_incident import CreateIncidentRequest, CreateIncidentUseCase
from ...application.use_cases.update_incident_status import (
    UpdateIncidentStatusRequest,
    UpdateIncidentStatusUseCase
)
from ..schemas.incident_schemas import (
    IncidentCreateRequest,
    IncidentUpdateRequest,
    IncidentStatusUpdateRequest,
    IncidentResponse,
    IncidentListResponse,
    LocationSchema
)
from ..schemas.common_schemas import ErrorResponse
from ..dependencies import (
    get_create_incident_use_case,
    get_update_incident_status_use_case,
    get_incident_repository
)


router = APIRouter(prefix="/incidents", tags=["Incidents"])


def _map_location_to_domain(location: LocationSchema) -> Location:
    """Map API location schema to domain Location value object."""
    return Location(
        latitude=location.latitude,
        longitude=location.longitude,
        address=location.address
    )


def _map_location_to_schema(location: Location) -> LocationSchema:
    """Map domain Location to API schema."""
    return LocationSchema(
        latitude=location.latitude,
        longitude=location.longitude,
        address=location.address
    )


def _map_incident_to_response(incident) -> IncidentResponse:
    """Map domain Incident entity to API response."""
    return IncidentResponse(
        id=incident.id,
        incident_number=incident.incident_number,
        type=incident.type.value,
        severity=incident.severity.value,
        status=incident.status.value,
        location=_map_location_to_schema(incident.location),
        description=incident.description,
        reported_by=incident.reported_by,
        reported_at=incident.reported_at,
        resolved_at=incident.resolved_at,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
        created_by=incident.created_by,
        updated_by=incident.updated_by,
        version=incident.version
    )


@router.post(
    "",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new incident",
    description="Create a new emergency incident. Automatically generates incident number.",
    responses={
        201: {"description": "Incident created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def create_incident(
    request_data: IncidentCreateRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Create a new incident.
    
    This is a thin orchestration layer - all business logic is in the use case.
    """
    try:
        # Get use case
        use_case = get_create_incident_use_case(db)
        
        # Map API request to use case request
        use_case_request = CreateIncidentRequest(
            type=IncidentType(request_data.type),
            severity=Severity(request_data.severity),
            location=_map_location_to_domain(request_data.location),
            description=request_data.description,
            reported_by=request_data.reported_by,
            actor="System",  # TODO: Get from authentication context
            ip_address=request.client.host if request.client else None
        )
        
        # Execute use case
        incident = use_case.execute(use_case_request)
        
        # Commit transaction
        db.commit()
        
        # Map domain entity to API response
        return _map_incident_to_response(incident)
        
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
    "",
    response_model=IncidentListResponse,
    summary="List incidents",
    description="Get list of incidents with optional filtering and pagination.",
    responses={
        200: {"description": "List of incidents"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_incidents(
    status_filter: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    List incidents with optional filtering.
    
    Query parameters:
    - status_filter: Filter by status (reported, assigned, responding, on_scene, resolved)
    - limit: Maximum number of results (default: 100)
    - offset: Number of results to skip (default: 0)
    """
    try:
        # Get repository
        incident_repo = get_incident_repository(db)
        
        # Parse status filter
        status_enum = IncidentStatus(status_filter) if status_filter else None
        
        # Query incidents
        incidents = incident_repo.get_all(
            status=status_enum,
            limit=limit,
            offset=offset
        )
        
        # Get total count
        total = incident_repo.count_by_status(status=status_enum)
        
        # Map to response
        return IncidentListResponse(
            incidents=[_map_incident_to_response(inc) for inc in incidents],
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
    "/{incident_id}",
    response_model=IncidentResponse,
    summary="Get incident by ID",
    description="Retrieve a specific incident by its ID.",
    responses={
        200: {"description": "Incident details"},
        404: {"model": ErrorResponse, "description": "Incident not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Get incident by ID."""
    try:
        # Get repository
        incident_repo = get_incident_repository(db)
        
        # Query incident
        incident = incident_repo.get_by_id(incident_id)
        
        if not incident:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Incident {incident_id} not found"}
            )
        
        # Map to response
        return _map_incident_to_response(incident)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.patch(
    "/{incident_id}/status",
    response_model=IncidentResponse,
    summary="Update incident status",
    description="Update the status of an incident. Validates state transitions.",
    responses={
        200: {"description": "Incident updated successfully"},
        400: {"model": ErrorResponse, "description": "Invalid status transition"},
        404: {"model": ErrorResponse, "description": "Incident not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def update_incident_status(
    incident_id: int,
    request_data: IncidentStatusUpdateRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Update incident status.
    
    State transitions are validated by the domain layer.
    """
    try:
        # Get use case
        use_case = get_update_incident_status_use_case(db)
        
        # Map API request to use case request
        use_case_request = UpdateIncidentStatusRequest(
            incident_id=incident_id,
            new_status=IncidentStatus(request_data.status),
            actor="System",  # TODO: Get from authentication context
            ip_address=request.client.host if request.client else None
        )
        
        # Execute use case
        incident = use_case.execute(use_case_request)
        
        # Commit transaction
        db.commit()
        
        # Map to response
        return _map_incident_to_response(incident)
        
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
