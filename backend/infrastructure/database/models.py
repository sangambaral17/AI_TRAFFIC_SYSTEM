"""
SQLAlchemy Models - Database Schema

Defines the database schema using SQLAlchemy 2.0 ORM models.
These models map to database tables and are separate from domain entities.
"""
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, ForeignKey, JSON,
    CheckConstraint, Index
)
from sqlalchemy.sql import func
from .database import Base


class IncidentModel(Base):
    """
    Incident table model.
    
    Stores emergency incidents with full audit trail.
    """
    __tablename__ = "incidents"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Business identifier
    incident_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # Core attributes
    type = Column(String(20), nullable=False, index=True)
    severity = Column(String(20), nullable=False, index=True)
    status = Column(String(20), nullable=False, index=True, default="reported")
    
    # Location
    location_address = Column(String(500), nullable=False)
    location_lat = Column(Float, nullable=False)
    location_lon = Column(Float, nullable=False)
    
    # Description
    description = Column(Text, nullable=False)
    
    # Reporting
    reported_by = Column(String(100), nullable=False, default="System")
    reported_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    created_by = Column(String(100), nullable=False, default="System")
    updated_by = Column(String(100), nullable=False, default="System")
    
    # Optimistic locking
    version = Column(Integer, nullable=False, default=1)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("type IN ('accident', 'fire', 'medical', 'hazard')", name="check_incident_type"),
        CheckConstraint("severity IN ('minor', 'moderate', 'severe', 'critical')", name="check_severity"),
        CheckConstraint("status IN ('reported', 'assigned', 'responding', 'on_scene', 'resolved')", name="check_incident_status"),
        CheckConstraint("location_lat BETWEEN -90 AND 90", name="check_latitude"),
        CheckConstraint("location_lon BETWEEN -180 AND 180", name="check_longitude"),
        Index("idx_incident_status_created", "status", "created_at"),
        Index("idx_incident_location", "location_lat", "location_lon"),
    )


class ResourceModel(Base):
    """
    Resource table model.
    
    Stores emergency response resources (police, ambulance, fire).
    """
    __tablename__ = "resources"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Business identifier
    resource_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # Core attributes
    type = Column(String(20), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    status = Column(String(20), nullable=False, index=True, default="available")
    
    # Station location (home base)
    station_name = Column(String(200), nullable=False)
    station_lat = Column(Float, nullable=False)
    station_lon = Column(Float, nullable=False)
    
    # Current location
    current_lat = Column(Float, nullable=False)
    current_lon = Column(Float, nullable=False)
    
    # Additional info
    capabilities = Column(Text, nullable=True)
    contact_number = Column(String(50), nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    created_by = Column(String(100), nullable=False, default="System")
    updated_by = Column(String(100), nullable=False, default="System")
    
    # Optimistic locking
    version = Column(Integer, nullable=False, default=1)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("type IN ('police', 'ambulance', 'fire')", name="check_resource_type"),
        CheckConstraint("status IN ('available', 'assigned', 'responding', 'on_scene', 'unavailable')", name="check_resource_status"),
        CheckConstraint("station_lat BETWEEN -90 AND 90", name="check_station_latitude"),
        CheckConstraint("station_lon BETWEEN -180 AND 180", name="check_station_longitude"),
        CheckConstraint("current_lat BETWEEN -90 AND 90", name="check_current_latitude"),
        CheckConstraint("current_lon BETWEEN -180 AND 180", name="check_current_longitude"),
        Index("idx_resource_type_status", "type", "status"),
        Index("idx_resource_current_location", "current_lat", "current_lon"),
    )


class AssignmentModel(Base):
    """
    Assignment table model.
    
    Links resources to incidents with lifecycle tracking.
    """
    __tablename__ = "assignments"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    incident_id = Column(Integer, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    resource_id = Column(Integer, ForeignKey("resources.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Lifecycle timestamps
    assigned_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    arrived_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metrics
    distance_km = Column(Float, nullable=True)
    estimated_time_min = Column(Integer, nullable=True)
    actual_time_min = Column(Integer, nullable=True)
    
    # Audit fields
    created_by = Column(String(100), nullable=False, default="System")
    updated_by = Column(String(100), nullable=False, default="System")
    
    # Optimistic locking
    version = Column(Integer, nullable=False, default=1)
    
    # Constraints
    __table_args__ = (
        Index("idx_assignment_incident", "incident_id", "assigned_at"),
        Index("idx_assignment_resource", "resource_id", "assigned_at"),
    )


class AuditEventModel(Base):
    """
    Audit event table model.
    
    Immutable append-only audit log for complete traceability.
    """
    __tablename__ = "audit_events"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # When and who
    timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)
    actor = Column(String(100), nullable=False, index=True)
    
    # What happened
    action = Column(String(50), nullable=False, index=True)
    entity_type = Column(String(50), nullable=False, index=True)
    entity_id = Column(Integer, nullable=True, index=True)
    
    # Details
    description = Column(Text, nullable=False)
    before_state = Column(JSON, nullable=True)
    after_state = Column(JSON, nullable=True)
    
    # Context
    ip_address = Column(String(50), nullable=True)
    session_id = Column(String(100), nullable=True)
    event_metadata = Column("metadata", JSON, nullable=True)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("action IN ('create', 'update', 'delete', 'status_change', 'assign', 'unassign', 'arrive', 'complete')", name="check_action"),
        CheckConstraint("entity_type IN ('incident', 'resource', 'assignment', 'user')", name="check_entity_type"),
        Index("idx_audit_entity", "entity_type", "entity_id", "timestamp"),
        Index("idx_audit_actor_timestamp", "actor", "timestamp"),
    )
