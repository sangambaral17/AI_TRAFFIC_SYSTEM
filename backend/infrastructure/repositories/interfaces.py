"""
Repository Interfaces - Abstract Base Classes

Defines contracts for data access without implementation details.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime

from ...domain.entities.incident import Incident
from ...domain.entities.resource import Resource
from ...domain.entities.assignment import Assignment
from ...domain.entities.audit_event import AuditEvent
from ...domain.value_objects.status import IncidentStatus, ResourceStatus, ResourceType


class IIncidentRepository(ABC):
    """Abstract interface for incident data access."""
    
    @abstractmethod
    def create(self, incident: Incident) -> Incident:
        """Create a new incident."""
        pass
    
    @abstractmethod
    def get_by_id(self, incident_id: int) -> Optional[Incident]:
        """Get incident by ID."""
        pass
    
    @abstractmethod
    def get_by_number(self, incident_number: str) -> Optional[Incident]:
        """Get incident by incident number."""
        pass
    
    @abstractmethod
    def get_all(
        self,
        status: Optional[IncidentStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Incident]:
        """Get all incidents with optional filtering."""
        pass
    
    @abstractmethod
    def update(self, incident: Incident) -> Incident:
        """Update existing incident."""
        pass
    
    @abstractmethod
    def delete(self, incident_id: int) -> bool:
        """Delete incident by ID."""
        pass
    
    @abstractmethod
    def count_by_status(self, status: Optional[IncidentStatus] = None) -> int:
        """Count incidents by status."""
        pass


class IResourceRepository(ABC):
    """Abstract interface for resource data access."""
    
    @abstractmethod
    def create(self, resource: Resource) -> Resource:
        """Create a new resource."""
        pass
    
    @abstractmethod
    def get_by_id(self, resource_id: int) -> Optional[Resource]:
        """Get resource by ID."""
        pass
    
    @abstractmethod
    def get_by_number(self, resource_number: str) -> Optional[Resource]:
        """Get resource by resource number."""
        pass
    
    @abstractmethod
    def get_all(
        self,
        resource_type: Optional[ResourceType] = None,
        status: Optional[ResourceStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Resource]:
        """Get all resources with optional filtering."""
        pass
    
    @abstractmethod
    def update(self, resource: Resource) -> Resource:
        """Update existing resource."""
        pass
    
    @abstractmethod
    def delete(self, resource_id: int) -> bool:
        """Delete resource by ID."""
        pass
    
    @abstractmethod
    def count_by_type_and_status(
        self,
        resource_type: Optional[ResourceType] = None,
        status: Optional[ResourceStatus] = None
    ) -> int:
        """Count resources by type and status."""
        pass


class IAssignmentRepository(ABC):
    """Abstract interface for assignment data access."""
    
    @abstractmethod
    def create(self, assignment: Assignment) -> Assignment:
        """Create a new assignment."""
        pass
    
    @abstractmethod
    def get_by_id(self, assignment_id: int) -> Optional[Assignment]:
        """Get assignment by ID."""
        pass
    
    @abstractmethod
    def get_by_incident(self, incident_id: int) -> List[Assignment]:
        """Get all assignments for an incident."""
        pass
    
    @abstractmethod
    def get_by_resource(self, resource_id: int) -> List[Assignment]:
        """Get all assignments for a resource."""
        pass
    
    @abstractmethod
    def get_active_by_resource(self, resource_id: int) -> Optional[Assignment]:
        """Get active assignment for a resource (if any)."""
        pass
    
    @abstractmethod
    def update(self, assignment: Assignment) -> Assignment:
        """Update existing assignment."""
        pass
    
    @abstractmethod
    def delete(self, assignment_id: int) -> bool:
        """Delete assignment by ID."""
        pass


class IAuditEventRepository(ABC):
    """Abstract interface for audit event data access."""
    
    @abstractmethod
    def create(self, event: AuditEvent) -> AuditEvent:
        """Create a new audit event (append-only)."""
        pass
    
    @abstractmethod
    def get_by_id(self, event_id: int) -> Optional[AuditEvent]:
        """Get audit event by ID."""
        pass
    
    @abstractmethod
    def get_all(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        actor: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AuditEvent]:
        """Get audit events with optional filtering."""
        pass
    
    @abstractmethod
    def count(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None
    ) -> int:
        """Count audit events."""
        pass
