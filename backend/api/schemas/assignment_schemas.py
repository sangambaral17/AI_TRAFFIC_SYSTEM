"""
Assignment API Schemas

Request and response models for assignment endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AssignmentResponse(BaseModel):
    """Assignment response model."""
    id: int
    incident_id: int
    resource_id: int
    assigned_at: datetime
    arrived_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    distance_km: Optional[float] = None
    estimated_time_min: Optional[int] = None
    actual_time_min: Optional[int] = None
    created_by: str
    updated_by: str
    version: int
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "incident_id": 1,
                "resource_id": 3,
                "assigned_at": "2026-01-31T10:15:02Z",
                "arrived_at": None,
                "completed_at": None,
                "distance_km": 2.5,
                "estimated_time_min": 10,
                "actual_time_min": None,
                "created_by": "System",
                "updated_by": "System",
                "version": 1
            }
        }


class AssignmentArrivalRequest(BaseModel):
    """Request to mark assignment as arrived."""
    pass  # No additional fields needed, timestamp is automatic


class AssignmentCompletionRequest(BaseModel):
    """Request to mark assignment as completed."""
    pass  # No additional fields needed, timestamp is automatic


class AssignResourcesResponse(BaseModel):
    """Response from automatic resource assignment."""
    incident_id: int
    assignments: list[AssignmentResponse]
    explanation: str
    warnings: list[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "incident_id": 1,
                "assignments": [],
                "explanation": "Assignment for INC-0001:\n  Type: Accident, Severity: Severe\n  Assigned 3 resource(s)...",
                "warnings": []
            }
        }


class AssignmentListResponse(BaseModel):
    """List of assignments."""
    assignments: list[AssignmentResponse]
    total: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "assignments": [],
                "total": 5
            }
        }
