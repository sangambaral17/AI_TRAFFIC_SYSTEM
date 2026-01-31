"""
Update Incident Status Use Case

Orchestrates incident status updates with validation.
"""
from dataclasses import dataclass
from typing import Optional

from ...domain.entities.incident import Incident
from ...domain.entities.audit_event import AuditEvent, AuditAction, EntityType
from ...domain.value_objects.status import IncidentStatus
from ...infrastructure.repositories.interfaces import (
    IIncidentRepository,
    IAuditEventRepository
)


@dataclass
class UpdateIncidentStatusRequest:
    """Request to update incident status."""
    incident_id: int
    new_status: IncidentStatus
    actor: str = "System"
    ip_address: Optional[str] = None


class UpdateIncidentStatusUseCase:
    """
    Use case for updating incident status.
    
    Responsibilities:
    1. Load incident
    2. Validate status transition
    3. Update incident status
    4. Persist changes
    5. Create audit event
    """
    
    def __init__(
        self,
        incident_repository: IIncidentRepository,
        audit_repository: IAuditEventRepository
    ):
        """Initialize use case with repositories."""
        self.incident_repository = incident_repository
        self.audit_repository = audit_repository
    
    def execute(self, request: UpdateIncidentStatusRequest) -> Incident:
        """
        Execute the use case.
        
        Args:
            request: Update status request
            
        Returns:
            Updated incident
            
        Raises:
            ValueError: If incident not found or transition invalid
        """
        # Load incident
        incident = self.incident_repository.get_by_id(request.incident_id)
        if not incident:
            raise ValueError(f"Incident {request.incident_id} not found")
        
        # Capture old status for audit
        old_status = incident.status
        
        # Transition to new status (domain validation happens here)
        incident.transition_to(request.new_status, updated_by=request.actor)
        
        # Persist changes
        incident = self.incident_repository.update(incident)
        
        # Create audit event
        audit_event = AuditEvent(
            actor=request.actor,
            action=AuditAction.STATUS_CHANGE,
            entity_type=EntityType.INCIDENT,
            entity_id=incident.id,
            description=(
                f"Incident {incident.incident_number} status changed "
                f"from {old_status.value} to {request.new_status.value}"
            ),
            before_state={"status": old_status.value},
            after_state={"status": request.new_status.value},
            ip_address=request.ip_address
        )
        self.audit_repository.create(audit_event)
        
        return incident
