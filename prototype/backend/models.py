"""
Data models for AITMS Phase-1 Prototype
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# ============================================================================
# INCIDENT MODELS
# ============================================================================

class IncidentCreate(BaseModel):
    """Model for creating a new incident"""
    type: str = Field(..., description="Incident type: accident, fire, medical, hazard")
    severity: str = Field(..., description="Severity: minor, moderate, severe, critical")
    location_address: str = Field(..., description="Human-readable address")
    location_lat: float = Field(..., description="Latitude")
    location_lon: float = Field(..., description="Longitude")
    description: str = Field(..., description="Incident description")
    reported_by: str = Field(default="Dispatcher", description="Who reported the incident")

class IncidentUpdate(BaseModel):
    """Model for updating incident status"""
    status: str = Field(..., description="New status: reported, assigned, responding, on_scene, resolved")

class Incident(BaseModel):
    """Complete incident model"""
    id: int
    incident_number: str
    type: str
    severity: str
    status: str
    location_address: str
    location_lat: float
    location_lon: float
    description: str
    reported_by: str
    reported_at: str
    resolved_at: Optional[str] = None
    created_at: str
    updated_at: str

# ============================================================================
# RESOURCE MODELS
# ============================================================================

class ResourceUpdate(BaseModel):
    """Model for updating resource status"""
    status: str = Field(..., description="New status: available, assigned, responding, on_scene, unavailable")
    current_lat: Optional[float] = None
    current_lon: Optional[float] = None

class Resource(BaseModel):
    """Complete resource model"""
    id: int
    resource_number: str
    type: str
    name: str
    station_name: str
    station_lat: float
    station_lon: float
    current_lat: float
    current_lon: float
    status: str
    capabilities: Optional[str] = None
    contact_number: Optional[str] = None
    created_at: str
    updated_at: str

# ============================================================================
# ASSIGNMENT MODELS
# ============================================================================

class AssignmentCreate(BaseModel):
    """Model for creating resource assignment"""
    incident_id: int
    resource_id: int
    distance_km: Optional[float] = None
    estimated_time_min: Optional[int] = None

class Assignment(BaseModel):
    """Complete assignment model"""
    id: int
    incident_id: int
    resource_id: int
    assigned_at: str
    arrived_at: Optional[str] = None
    completed_at: Optional[str] = None
    distance_km: Optional[float] = None
    estimated_time_min: Optional[int] = None

# ============================================================================
# AUDIT LOG MODELS
# ============================================================================

class AuditLog(BaseModel):
    """Audit log entry"""
    id: int
    timestamp: str
    user: str
    action: str
    entity_type: str
    entity_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None

# ============================================================================
# RESPONSE MODELS
# ============================================================================

class IncidentWithAssignments(Incident):
    """Incident with assigned resources"""
    assignments: List[dict] = []

class DashboardStats(BaseModel):
    """Dashboard statistics"""
    total_incidents: int
    active_incidents: int
    resolved_incidents: int
    total_resources: int
    available_resources: int
    police_available: int
    ambulance_available: int
    fire_available: int
