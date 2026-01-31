"""
Domain Entity - Resource

Represents an emergency response resource (police, ambulance, fire).
"""
from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass, field

from ..value_objects.location import Location
from ..value_objects.status import ResourceStatus, ResourceType


@dataclass
class Resource:
    """
    Resource domain entity representing emergency response units.
    
    A resource can be a police unit, ambulance, or fire truck that responds
    to incidents. It tracks location, status, and availability.
    """
    # Identity
    id: Optional[int] = None
    resource_number: Optional[str] = None
    
    # Core attributes
    type: ResourceType = field(default=ResourceType.POLICE)
    name: str = ""
    status: ResourceStatus = field(default=ResourceStatus.AVAILABLE)
    
    # Location
    station_location: Location = None  # Home base
    current_location: Location = None  # Current position
    
    # Capabilities and contact
    capabilities: Optional[List[str]] = None
    contact_number: Optional[str] = None
    
    # Audit fields
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: str = "System"
    updated_by: str = "System"
    
    # Version for optimistic locking
    version: int = 1
    
    def __post_init__(self):
        """Validate resource after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Resource name cannot be empty")
        
        if self.station_location is None:
            raise ValueError("Resource must have a station location")
        
        # If current location not set, use station location
        if self.current_location is None:
            self.current_location = self.station_location
        
        # Set timestamps if not provided
        if self.created_at is None:
            self.created_at = datetime.utcnow()
            
        if self.updated_at is None:
            self.updated_at = self.created_at
    
    def can_transition_to(self, new_status: ResourceStatus) -> bool:
        """
        Check if resource can transition to new status.
        
        Args:
            new_status: Desired status
            
        Returns:
            True if transition is valid
        """
        return ResourceStatus.can_transition(self.status.value, new_status.value)
    
    def transition_to(self, new_status: ResourceStatus, updated_by: str = "System") -> None:
        """
        Transition resource to new status with validation.
        
        Args:
            new_status: Desired status
            updated_by: User performing the transition
            
        Raises:
            ValueError: If transition is invalid
        """
        # Validate transition
        ResourceStatus.validate_transition(self.status.value, new_status.value)
        
        # Update status
        self.status = new_status
        self.updated_at = datetime.utcnow()
        self.updated_by = updated_by
        self.version += 1
    
    def assign(self, updated_by: str = "System") -> None:
        """
        Mark resource as assigned to an incident.
        
        Args:
            updated_by: User performing the action
            
        Raises:
            ValueError: If resource is not available
        """
        if self.status != ResourceStatus.AVAILABLE:
            raise ValueError(
                f"Cannot assign resource {self.resource_number}: "
                f"current status is {self.status.value}, must be available"
            )
        self.transition_to(ResourceStatus.ASSIGNED, updated_by)
    
    def mark_responding(self, updated_by: str = "System") -> None:
        """Mark resource as responding (en route to incident)."""
        self.transition_to(ResourceStatus.RESPONDING, updated_by)
    
    def mark_on_scene(self, updated_by: str = "System") -> None:
        """Mark resource as on scene (arrived at incident)."""
        self.transition_to(ResourceStatus.ON_SCENE, updated_by)
    
    def mark_available(self, updated_by: str = "System") -> None:
        """Mark resource as available (ready for assignment)."""
        self.transition_to(ResourceStatus.AVAILABLE, updated_by)
        # Return to station location when becoming available
        self.current_location = self.station_location
    
    def mark_unavailable(self, updated_by: str = "System") -> None:
        """Mark resource as unavailable (out of service)."""
        self.transition_to(ResourceStatus.UNAVAILABLE, updated_by)
    
    def update_location(self, new_location: Location, updated_by: str = "System") -> None:
        """
        Update current location of resource.
        
        Args:
            new_location: New location
            updated_by: User performing the update
        """
        self.current_location = new_location
        self.updated_at = datetime.utcnow()
        self.updated_by = updated_by
        self.version += 1
    
    def is_available(self) -> bool:
        """Check if resource is available for assignment."""
        return self.status == ResourceStatus.AVAILABLE
    
    def is_active(self) -> bool:
        """Check if resource is actively working on an incident."""
        return self.status in {
            ResourceStatus.ASSIGNED,
            ResourceStatus.RESPONDING,
            ResourceStatus.ON_SCENE
        }
    
    def distance_to(self, location: Location) -> float:
        """
        Calculate distance from current location to given location.
        
        Args:
            location: Target location
            
        Returns:
            Distance in kilometers
        """
        return self.current_location.distance_to(location)
    
    def __str__(self) -> str:
        """String representation of resource."""
        return (
            f"Resource {self.resource_number or 'NEW'}: "
            f"{self.name} ({self.type.value}) - {self.status.value}"
        )
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return (
            f"Resource(id={self.id}, number={self.resource_number}, "
            f"type={self.type.value}, status={self.status.value})"
        )
