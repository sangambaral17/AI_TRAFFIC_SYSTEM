"""
Create Incident Use Case

Orchestrates the creation of a new incident with automatic resource assignment.
"""
from dataclasses import dataclass
from typing import List, Optional

from ...domain.entities.incident import Incident
from ...domain.entities.assignment import Assignment
from ...domain.entities.audit_event import AuditEvent, AuditAction, EntityType
from ...domain.value_objects.location import Location
from ...domain.value_objects.status import IncidentType, Severity
from ...infrastructure.repositories.interfaces import (
    IIncidentRepository,
    IAssignmentRepository,
    IAuditEventRepository
)
from ..services.assignment_service import AssignmentService, ResourceWithDistance


@dataclass
class CreateIncidentRequest:
    """Request to create a new incident."""
    type: IncidentType
    severity: Severity
    location: Location
    description: str
    reported_by: str = "System"
    actor: str = "System"  # Who is creating the incident
    ip_address: Optional[str] = None


@dataclass
class CreateIncidentResponse:
    """Response from incident creation."""
    incident: Incident
    assignments: List[Assignment]
    explanation: str
    warnings: List[str]


class CreateIncidentUseCase:
    """
    Use case for creating a new incident.
    
    Responsibilities:
    1. Validate input data
    2. Create incident entity
    3. Persist incident
    4. Create audit event
    5. Return result
    
    Note: Resource assignment is handled by a separate use case
    """
    
    def __init__(
        self,
        incident_repository: IIncidentRepository,
        audit_repository: IAuditEventRepository
    ):
        """
        Initialize use case with repositories.
        
        Args:
            incident_repository: Incident repository
            audit_repository: Audit event repository
        """
        self.incident_repository = incident_repository
        self.audit_repository = audit_repository
    
    def execute(self, request: CreateIncidentRequest) -> Incident:
        """
        Execute the use case.
        
        Args:
            request: Create incident request
            
        Returns:
            Created incident
            
        Raises:
            ValueError: If validation fails
        """
        # Create incident entity (domain validation happens here)
        incident = Incident(
            type=request.type,
            severity=request.severity,
            location=request.location,
            description=request.description,
            reported_by=request.reported_by,
            created_by=request.actor,
            updated_by=request.actor
        )
        
        # Persist incident
        incident = self.incident_repository.create(incident)
        
        # Create audit event
        audit_event = AuditEvent(
            actor=request.actor,
            action=AuditAction.CREATE,
            entity_type=EntityType.INCIDENT,
            entity_id=incident.id,
            description=f"Created incident {incident.incident_number}: {incident.type.value} ({incident.severity.value})",
            after_state={
                "incident_number": incident.incident_number,
                "type": incident.type.value,
                "severity": incident.severity.value,
                "status": incident.status.value,
                "location": incident.location.address
            },
            ip_address=request.ip_address
        )
        self.audit_repository.create(audit_event)
        
        return incident
