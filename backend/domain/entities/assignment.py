"""
Domain Entity - Assignment

Represents the assignment of a resource to an incident.
"""
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class Assignment:
    """
    Assignment domain entity linking resources to incidents.
    
    Tracks the lifecycle of a resource assignment from assignment through
    arrival to completion, including distance and time estimates.
    """
    # Identity
    id: Optional[int] = None
    
    # Relationships
    incident_id: int = None
    resource_id: int = None
    
    # Lifecycle timestamps
    assigned_at: Optional[datetime] = None
    arrived_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Metrics
    distance_km: Optional[float] = None
    estimated_time_min: Optional[int] = None
    actual_time_min: Optional[int] = None
    
    # Audit fields
    created_by: str = "System"
    updated_by: str = "System"
    updated_at: Optional[datetime] = None
    
    # Version for optimistic locking
    version: int = 1
    
    def __post_init__(self):
        """Validate assignment after initialization."""
        if self.incident_id is None:
            raise ValueError("Assignment must have an incident_id")
        
        if self.resource_id is None:
            raise ValueError("Assignment must have a resource_id")
        
        # Set assigned timestamp if not provided
        if self.assigned_at is None:
            self.assigned_at = datetime.utcnow()
            
        if self.updated_at is None:
            self.updated_at = self.assigned_at
    
    def mark_arrived(self, updated_by: str = "System") -> None:
        """
        Mark resource as arrived at incident location.
        
        Args:
            updated_by: User performing the action
            
        Raises:
            ValueError: If already arrived or completed
        """
        if self.arrived_at is not None:
            raise ValueError("Resource has already arrived")
        
        if self.completed_at is not None:
            raise ValueError("Assignment is already completed")
        
        self.arrived_at = datetime.utcnow()
        self.updated_by = updated_by
        self.version += 1
        
        # Calculate actual travel time
        if self.assigned_at:
            delta = self.arrived_at - self.assigned_at
            self.actual_time_min = int(delta.total_seconds() / 60)
    
    def mark_completed(self, updated_by: str = "System") -> None:
        """
        Mark assignment as completed.
        
        Args:
            updated_by: User performing the action
            
        Raises:
            ValueError: If not yet arrived or already completed
        """
        if self.arrived_at is None:
            raise ValueError("Cannot complete assignment before arrival")
        
        if self.completed_at is not None:
            raise ValueError("Assignment is already completed")
        
        self.completed_at = datetime.utcnow()
        self.updated_by = updated_by
        self.version += 1
    
    def is_active(self) -> bool:
        """Check if assignment is still active (not completed)."""
        return self.completed_at is None
    
    def is_completed(self) -> bool:
        """Check if assignment is completed."""
        return self.completed_at is not None
    
    def has_arrived(self) -> bool:
        """Check if resource has arrived at incident."""
        return self.arrived_at is not None
    
    def is_en_route(self) -> bool:
        """Check if resource is en route (assigned but not arrived)."""
        return self.arrived_at is None and self.completed_at is None
    
    def get_response_time_minutes(self) -> Optional[int]:
        """
        Get actual response time in minutes.
        
        Returns:
            Response time in minutes, or None if not yet arrived
        """
        return self.actual_time_min
    
    def __str__(self) -> str:
        """String representation of assignment."""
        status = "completed" if self.is_completed() else \
                 "arrived" if self.has_arrived() else "en route"
        return (
            f"Assignment: Resource {self.resource_id} → "
            f"Incident {self.incident_id} ({status})"
        )
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return (
            f"Assignment(id={self.id}, "
            f"incident_id={self.incident_id}, "
            f"resource_id={self.resource_id}, "
            f"completed={self.is_completed()})"
        )
