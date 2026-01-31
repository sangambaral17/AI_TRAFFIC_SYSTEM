"""
Domain Value Objects - Status Enums and Validators

Defines status enums for incidents and resources with transition validation.
"""
from enum import Enum
from typing import Set, Dict


class IncidentStatus(str, Enum):
    """
    Valid incident status values.
    
    Lifecycle: REPORTED → ASSIGNED → RESPONDING → ON_SCENE → RESOLVED
    """
    REPORTED = "reported"
    ASSIGNED = "assigned"
    RESPONDING = "responding"
    ON_SCENE = "on_scene"
    RESOLVED = "resolved"
    
    @classmethod
    def valid_transitions(cls) -> Dict[str, Set[str]]:
        """
        Define valid state transitions.
        
        Returns:
            Dictionary mapping current status to set of valid next statuses
        """
        return {
            cls.REPORTED.value: {cls.ASSIGNED.value},
            cls.ASSIGNED.value: {cls.RESPONDING.value},
            cls.RESPONDING.value: {cls.ON_SCENE.value},
            cls.ON_SCENE.value: {cls.RESOLVED.value},
            cls.RESOLVED.value: set()  # Terminal state
        }
    
    @classmethod
    def can_transition(cls, from_status: str, to_status: str) -> bool:
        """
        Check if transition from one status to another is valid.
        
        Args:
            from_status: Current status
            to_status: Desired next status
            
        Returns:
            True if transition is valid, False otherwise
        """
        transitions = cls.valid_transitions()
        return to_status in transitions.get(from_status, set())
    
    @classmethod
    def validate_transition(cls, from_status: str, to_status: str) -> None:
        """
        Validate status transition, raising exception if invalid.
        
        Args:
            from_status: Current status
            to_status: Desired next status
            
        Raises:
            ValueError: If transition is invalid
        """
        if not cls.can_transition(from_status, to_status):
            valid_next = cls.valid_transitions().get(from_status, set())
            if valid_next:
                raise ValueError(
                    f"Invalid status transition from '{from_status}' to '{to_status}'. "
                    f"Valid next statuses: {', '.join(valid_next)}"
                )
            else:
                raise ValueError(
                    f"Cannot transition from terminal status '{from_status}'"
                )


class ResourceStatus(str, Enum):
    """
    Valid resource status values.
    
    Lifecycle: AVAILABLE → ASSIGNED → RESPONDING → ON_SCENE → AVAILABLE
                                                              ↓
                                                         UNAVAILABLE
    """
    AVAILABLE = "available"
    ASSIGNED = "assigned"
    RESPONDING = "responding"
    ON_SCENE = "on_scene"
    UNAVAILABLE = "unavailable"
    
    @classmethod
    def valid_transitions(cls) -> Dict[str, Set[str]]:
        """
        Define valid state transitions.
        
        Returns:
            Dictionary mapping current status to set of valid next statuses
        """
        return {
            cls.AVAILABLE.value: {cls.ASSIGNED.value, cls.UNAVAILABLE.value},
            cls.ASSIGNED.value: {cls.RESPONDING.value, cls.AVAILABLE.value},
            cls.RESPONDING.value: {cls.ON_SCENE.value, cls.AVAILABLE.value},
            cls.ON_SCENE.value: {cls.AVAILABLE.value, cls.UNAVAILABLE.value},
            cls.UNAVAILABLE.value: {cls.AVAILABLE.value}
        }
    
    @classmethod
    def can_transition(cls, from_status: str, to_status: str) -> bool:
        """Check if transition is valid."""
        transitions = cls.valid_transitions()
        return to_status in transitions.get(from_status, set())
    
    @classmethod
    def validate_transition(cls, from_status: str, to_status: str) -> None:
        """Validate status transition, raising exception if invalid."""
        if not cls.can_transition(from_status, to_status):
            valid_next = cls.valid_transitions().get(from_status, set())
            raise ValueError(
                f"Invalid status transition from '{from_status}' to '{to_status}'. "
                f"Valid next statuses: {', '.join(valid_next)}"
            )


class IncidentType(str, Enum):
    """Valid incident types."""
    ACCIDENT = "accident"
    FIRE = "fire"
    MEDICAL = "medical"
    HAZARD = "hazard"


class Severity(str, Enum):
    """Valid severity levels."""
    MINOR = "minor"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"


class ResourceType(str, Enum):
    """Valid resource types."""
    POLICE = "police"
    AMBULANCE = "ambulance"
    FIRE = "fire"
