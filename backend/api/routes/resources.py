"""
Resource Routes

Thin orchestration layer for resource endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Optional

from ...infrastructure.database.database import get_db
from ...domain.entities.resource import Resource
from ...domain.value_objects.location import Location
from ...domain.value_objects.status import ResourceType, ResourceStatus
from ..schemas.resource_schemas import (
    ResourceCreateRequest,
    ResourceUpdateRequest,
    ResourceStatusUpdateRequest,
    ResourceResponse,
    ResourceListResponse,
    LocationSchema
)
from ..schemas.common_schemas import ErrorResponse
from ..dependencies import get_resource_repository, get_audit_repository
from ...domain.entities.audit_event import AuditEvent, AuditAction, EntityType


router = APIRouter(prefix="/resources", tags=["Resources"])


def _map_location_to_domain(location: LocationSchema) -> Location:
    """Map API location schema to domain Location."""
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


def _map_resource_to_response(resource: Resource) -> ResourceResponse:
    """Map domain Resource entity to API response."""
    return ResourceResponse(
        id=resource.id,
        resource_number=resource.resource_number,
        type=resource.type.value,
        name=resource.name,
        status=resource.status.value,
        station_location=_map_location_to_schema(resource.station_location),
        current_location=_map_location_to_schema(resource.current_location),
        capabilities=resource.capabilities,
        contact_number=resource.contact_number,
        created_at=resource.created_at,
        updated_at=resource.updated_at,
        created_by=resource.created_by,
        updated_by=resource.updated_by,
        version=resource.version
    )


@router.post(
    "",
    response_model=ResourceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new resource",
    description="Create a new emergency response resource.",
    responses={
        201: {"description": "Resource created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def create_resource(
    request_data: ResourceCreateRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """Create a new resource."""
    try:
        # Get repositories
        resource_repo = get_resource_repository(db)
        audit_repo = get_audit_repository(db)
        
        # Create domain entity
        station_location = _map_location_to_domain(request_data.station_location)
        
        resource = Resource(
            type=ResourceType(request_data.type),
            name=request_data.name,
            station_location=station_location,
            current_location=station_location,  # Initially at station
            capabilities=request_data.capabilities,
            contact_number=request_data.contact_number,
            created_by="System",  # TODO: Get from auth context
            updated_by="System"
        )
        
        # Persist
        resource = resource_repo.create(resource)
        
        # Create audit event
        audit_event = AuditEvent(
            actor="System",  # TODO: Get from auth context
            action=AuditAction.CREATE,
            entity_type=EntityType.RESOURCE,
            entity_id=resource.id,
            description=f"Created resource {resource.resource_number}: {resource.name}",
            after_state={
                "resource_number": resource.resource_number,
                "type": resource.type.value,
                "name": resource.name,
                "status": resource.status.value
            },
            ip_address=request.client.host if request.client else None
        )
        audit_repo.create(audit_event)
        
        # Commit
        db.commit()
        
        return _map_resource_to_response(resource)
        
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
    response_model=ResourceListResponse,
    summary="List resources",
    description="Get list of resources with optional filtering.",
    responses={
        200: {"description": "List of resources"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_resources(
    type_filter: Optional[str] = None,
    status_filter: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List resources with optional filtering."""
    try:
        resource_repo = get_resource_repository(db)
        
        # Parse filters
        type_enum = ResourceType(type_filter) if type_filter else None
        status_enum = ResourceStatus(status_filter) if status_filter else None
        
        # Query
        resources = resource_repo.get_all(
            resource_type=type_enum,
            status=status_enum,
            limit=limit,
            offset=offset
        )
        
        # Get total
        total = resource_repo.count_by_type_and_status(
            resource_type=type_enum,
            status=status_enum
        )
        
        return ResourceListResponse(
            resources=[_map_resource_to_response(r) for r in resources],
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
    "/{resource_id}",
    response_model=ResourceResponse,
    summary="Get resource by ID",
    description="Retrieve a specific resource by its ID.",
    responses={
        200: {"description": "Resource details"},
        404: {"model": ErrorResponse, "description": "Resource not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_resource(
    resource_id: int,
    db: Session = Depends(get_db)
):
    """Get resource by ID."""
    try:
        resource_repo = get_resource_repository(db)
        resource = resource_repo.get_by_id(resource_id)
        
        if not resource:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Resource {resource_id} not found"}
            )
        
        return _map_resource_to_response(resource)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalError", "message": "An unexpected error occurred"}
        )


@router.patch(
    "/{resource_id}/location",
    response_model=ResourceResponse,
    summary="Update resource location",
    description="Update the current location of a resource.",
    responses={
        200: {"description": "Resource updated successfully"},
        404: {"model": ErrorResponse, "description": "Resource not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def update_resource_location(
    resource_id: int,
    request_data: ResourceUpdateRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """Update resource location."""
    try:
        resource_repo = get_resource_repository(db)
        audit_repo = get_audit_repository(db)
        
        resource = resource_repo.get_by_id(resource_id)
        if not resource:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Resource {resource_id} not found"}
            )
        
        # Update location if provided
        if request_data.current_location:
            new_location = _map_location_to_domain(request_data.current_location)
            resource.update_location(new_location, updated_by="System")
            
            # Persist
            resource = resource_repo.update(resource)
            
            # Audit
            audit_event = AuditEvent(
                actor="System",
                action=AuditAction.UPDATE,
                entity_type=EntityType.RESOURCE,
                entity_id=resource.id,
                description=f"Updated location for {resource.resource_number}",
                after_state={"location": request_data.current_location.address},
                ip_address=request.client.host if request.client else None
            )
            audit_repo.create(audit_event)
        
        db.commit()
        return _map_resource_to_response(resource)
        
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
