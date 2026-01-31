"""
Resource API Schemas

Request and response models for resource endpoints.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from .incident_schemas import LocationSchema


class ResourceCreateRequest(BaseModel):
    """Request to create a new resource."""
    type: str = Field(..., description="Resource type: police, ambulance, fire")
    name: str = Field(..., min_length=1, max_length=200, description="Resource name")
    station_location: LocationSchema = Field(..., description="Station (home base) location")
    capabilities: Optional[str] = Field(None, max_length=1000, description="Resource capabilities")
    contact_number: Optional[str] = Field(None, max_length=50, description="Contact number")
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v: str) -> str:
        valid_types = ['police', 'ambulance', 'fire']
        if v.lower() not in valid_types:
            raise ValueError(f"Invalid resource type. Must be one of: {', '.join(valid_types)}")
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "type": "police",
                "name": "Kathmandu Police Unit 1",
                "station_location": {
                    "latitude": 27.7000,
                    "longitude": 85.3200,
                    "address": "Kathmandu Metropolitan Police Station"
                },
                "capabilities": "Traffic control, accident investigation",
                "contact_number": "+977-1-4200000"
            }
        }


class ResourceUpdateRequest(BaseModel):
    """Request to update resource details."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    capabilities: Optional[str] = Field(None, max_length=1000)
    contact_number: Optional[str] = Field(None, max_length=50)
    current_location: Optional[LocationSchema] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "current_location": {
                    "latitude": 27.7172,
                    "longitude": 85.3240,
                    "address": "Ring Road, Koteshwor"
                }
            }
        }


class ResourceStatusUpdateRequest(BaseModel):
    """Request to update resource status."""
    status: str = Field(..., description="New status: available, assigned, responding, on_scene, unavailable")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str) -> str:
        valid_statuses = ['available', 'assigned', 'responding', 'on_scene', 'unavailable']
        if v.lower() not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "available"
            }
        }


class ResourceResponse(BaseModel):
    """Resource response model."""
    id: int
    resource_number: str
    type: str
    name: str
    status: str
    station_location: LocationSchema
    current_location: LocationSchema
    capabilities: Optional[str] = None
    contact_number: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    created_by: str
    updated_by: str
    version: int
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "resource_number": "POL-0001",
                "type": "police",
                "name": "Kathmandu Police Unit 1",
                "status": "available",
                "station_location": {
                    "latitude": 27.7000,
                    "longitude": 85.3200,
                    "address": "Kathmandu Metropolitan Police Station"
                },
                "current_location": {
                    "latitude": 27.7000,
                    "longitude": 85.3200,
                    "address": "Kathmandu Metropolitan Police Station"
                },
                "capabilities": "Traffic control, accident investigation",
                "contact_number": "+977-1-4200000",
                "created_at": "2026-01-31T09:00:00Z",
                "updated_at": "2026-01-31T09:00:00Z",
                "created_by": "System",
                "updated_by": "System",
                "version": 1
            }
        }


class ResourceListResponse(BaseModel):
    """List of resources with pagination."""
    resources: list[ResourceResponse]
    total: int
    limit: int
    offset: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "resources": [],
                "total": 15,
                "limit": 20,
                "offset": 0
            }
        }
