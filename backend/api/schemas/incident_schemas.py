"""
Incident API Schemas

Request and response models for incident endpoints.
Separate from domain entities to maintain API stability.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class LocationSchema(BaseModel):
    """Location schema for API requests/responses."""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude in decimal degrees")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude in decimal degrees")
    address: str = Field(..., min_length=1, max_length=500, description="Human-readable address")
    
    class Config:
        json_schema_extra = {
            "example": {
                "latitude": 27.7172,
                "longitude": 85.3240,
                "address": "Ring Road, Koteshwor, Kathmandu"
            }
        }


class IncidentCreateRequest(BaseModel):
    """Request to create a new incident."""
    type: str = Field(..., description="Incident type: accident, fire, medical, hazard")
    severity: str = Field(..., description="Severity: minor, moderate, severe, critical")
    location: LocationSchema = Field(..., description="Incident location")
    description: str = Field(..., min_length=1, max_length=2000, description="Incident description")
    reported_by: str = Field(default="System", max_length=100, description="Who reported the incident")
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v: str) -> str:
        valid_types = ['accident', 'fire', 'medical', 'hazard']
        if v.lower() not in valid_types:
            raise ValueError(f"Invalid incident type. Must be one of: {', '.join(valid_types)}")
        return v.lower()
    
    @field_validator('severity')
    @classmethod
    def validate_severity(cls, v: str) -> str:
        valid_severities = ['minor', 'moderate', 'severe', 'critical']
        if v.lower() not in valid_severities:
            raise ValueError(f"Invalid severity. Must be one of: {', '.join(valid_severities)}")
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "type": "accident",
                "severity": "severe",
                "location": {
                    "latitude": 27.7172,
                    "longitude": 85.3240,
                    "address": "Ring Road, Koteshwor, Kathmandu"
                },
                "description": "Multi-vehicle collision blocking two lanes",
                "reported_by": "Traffic Police"
            }
        }


class IncidentUpdateRequest(BaseModel):
    """Request to update incident details."""
    description: Optional[str] = Field(None, min_length=1, max_length=2000)
    
    class Config:
        json_schema_extra = {
            "example": {
                "description": "Updated: Three vehicles involved, minor injuries reported"
            }
        }


class IncidentStatusUpdateRequest(BaseModel):
    """Request to update incident status."""
    status: str = Field(..., description="New status: reported, assigned, responding, on_scene, resolved")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str) -> str:
        valid_statuses = ['reported', 'assigned', 'responding', 'on_scene', 'resolved']
        if v.lower() not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "responding"
            }
        }


class IncidentResponse(BaseModel):
    """Incident response model."""
    id: int
    incident_number: str
    type: str
    severity: str
    status: str
    location: LocationSchema
    description: str
    reported_by: str
    reported_at: datetime
    resolved_at: Optional[datetime] = None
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
                "incident_number": "INC-0001",
                "type": "accident",
                "severity": "severe",
                "status": "assigned",
                "location": {
                    "latitude": 27.7172,
                    "longitude": 85.3240,
                    "address": "Ring Road, Koteshwor, Kathmandu"
                },
                "description": "Multi-vehicle collision blocking two lanes",
                "reported_by": "Traffic Police",
                "reported_at": "2026-01-31T10:15:00Z",
                "resolved_at": None,
                "created_at": "2026-01-31T10:15:00Z",
                "updated_at": "2026-01-31T10:15:02Z",
                "created_by": "System",
                "updated_by": "System",
                "version": 2
            }
        }


class IncidentListResponse(BaseModel):
    """List of incidents with pagination."""
    incidents: list[IncidentResponse]
    total: int
    limit: int
    offset: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "incidents": [],
                "total": 10,
                "limit": 20,
                "offset": 0
            }
        }
