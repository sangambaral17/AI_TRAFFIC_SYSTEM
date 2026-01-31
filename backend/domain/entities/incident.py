"""
Domain Entity - Incident

Core domain entity representing an emergency incident with full business logic.
"""
from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass, field

from ..value_objects.location import Location
from ..value_objects.status import IncidentStatus, IncidentType, Severity


@dataclass
class Incident:
    """
    Incident domain entity with business rules and state management.
    
    An incident represents an emergency event that requires response coordination.
    It enforces state transitions and business invariants.
    """
    # Identity
    id: Optional[int] = None
    incident_number: Optional[str] = None
    
    # Core attributes
    type: IncidentType = field(default=IncidentType.ACCIDENT)
    severity: Severity = field(default=Severity.MODERATE)
    status: IncidentStatus = field(default=IncidentStatus.REPORTED)
    location: Location = None
    description: str = ""
    
    # Metadata
    reported_by: str = "System"
    reported_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    
    # Audit fields
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: str = "System"
    updated_by: str = "System"
    
    # Version for optimistic locking
    version: int = 1
    
    def __post_init__(self):
        """Validate incident after initialization."""
        if not self.description or not self.description.strip():
            raise ValueError("Incident description cannot be empty")
        
        if self.location is None:
            raise ValueError("Incident must have a location")
        
        if not isinstance(self.location, Location):
             # Try to convert if it's a dict?? No, strict type check for now or basic validation.
             # Ideally validation happens before entity creation or entity ensures it.
             pass

        if not isinstance(self.type, IncidentType):
            # If string passed, try to convert?
            try:
                self.type = IncidentType(self.type)
            except ValueError:
                raise ValueError(f"Invalid incident type: {self.type}")

        if not isinstance(self.severity, Severity):
            try:
                self.severity = Severity(self.severity)
            except ValueError:
                raise ValueError(f"Invalid severity: {self.severity}")

        # Set timestamps if not provided
        if self.reported_at is None:
            self.reported_at = datetime.utcnow()
        
        if self.created_at is None:
            self.created_at = datetime.utcnow()
            
        if self.updated_at is None:
            self.updated_at = self.created_at
    
    def can_transition_to(self, new_status: IncidentStatus) -> bool:
        """
        Check if incident can transition to new status.
        
        Args:
            new_status: Desired status
            
        Returns:
            True if transition is valid
        """
        return IncidentStatus.can_transition(self.status.value, new_status.value)
    
    def transition_to(self, new_status: IncidentStatus, updated_by: str = "System") -> None:
        """
        Transition incident to new status with validation.
        
        Args:
            new_status: Desired status
            updated_by: User performing the transition
            
        Raises:
            ValueError: If transition is invalid
        """
        # Validate transition
        IncidentStatus.validate_transition(self.status.value, new_status.value)
        
        # Update status
        old_status = self.status
        self.status = new_status
        self.updated_at = datetime.utcnow()
        self.updated_by = updated_by
        self.version += 1
        
        # Handle resolved status
        if new_status == IncidentStatus.RESOLVED and self.resolved_at is None:
            self.resolved_at = datetime.utcnow()
    
    def mark_as_assigned(self, updated_by: str = "System") -> None:
        """
        Mark incident as assigned (resources have been allocated).
        
        Args:
            updated_by: User performing the action
        """
        self.transition_to(IncidentStatus.ASSIGNED, updated_by)
    
    def mark_as_responding(self, updated_by: str = "System") -> None:
        """
        Mark incident as responding (resources are en route).
        
        Args:
            updated_by: User performing the action
        """
        self.transition_to(IncidentStatus.RESPONDING, updated_by)
    
    def mark_as_on_scene(self, updated_by: str = "System") -> None:
        """
        Mark incident as on scene (resources have arrived).
        
        Args:
            updated_by: User performing the action
        """
        self.transition_to(IncidentStatus.ON_SCENE, updated_by)
    
    def resolve(self, updated_by: str = "System") -> None:
        """
        Resolve the incident.
        
        Args:
            updated_by: User performing the action
        """
        self.transition_to(IncidentStatus.RESOLVED, updated_by)
    
    def is_active(self) -> bool:
        """Check if incident is still active (not resolved)."""
        return self.status != IncidentStatus.RESOLVED
    
    def is_resolved(self) -> bool:
        """Check if incident is resolved."""
        return self.status == IncidentStatus.RESOLVED
    
    def requires_resources(self) -> bool:
        """Check if incident still requires resource assignment."""
        return self.status == IncidentStatus.REPORTED
    
    def __str__(self) -> str:
        """String representation of incident."""
        return (
            f"Incident {self.incident_number or 'NEW'}: "
            f"{self.type.value} ({self.severity.value}) - "
            f"{self.status.value} at {self.location.address}"
        )
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return (
            f"Incident(id={self.id}, number={self.incident_number}, "
            f"type={self.type.value}, severity={self.severity.value}, "
            f"status={self.status.value})"
        )
