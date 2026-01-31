"""
Assign Resources Use Case

Orchestrates automatic resource assignment to an incident.
"""
from dataclasses import dataclass
from typing import List

from ...domain.entities.incident import Incident
from ...domain.entities.resource import Resource
from ...domain.entities.assignment import Assignment
from ...domain.entities.audit_event import AuditEvent, AuditAction, EntityType
from ...domain.value_objects.status import ResourceType, ResourceStatus
from ...infrastructure.repositories.interfaces import (
    IIncidentRepository,
    IResourceRepository,
    IAssignmentRepository,
    IAuditEventRepository
)
from ..services.assignment_service import AssignmentService, ResourceWithDistance


@dataclass
class AssignResourcesRequest:
    """Request to assign resources to an incident."""
    incident_id: int
    actor: str = "System"


@dataclass
class AssignResourcesResponse:
    """Response from resource assignment."""
    incident: Incident
    assignments: List[Assignment]
    explanation: str
    warnings: List[str]


class AssignResourcesUseCase:
    """
    Use case for assigning resources to an incident.
    
    Responsibilities:
    1. Load incident
    2. Determine required resources
    3. Find nearest available resources
    4. Create assignments
    5. Update incident and resource statuses
    6. Create audit events
    7. Return result with explanation
    """
    
    def __init__(
        self,
        incident_repository: IIncidentRepository,
        resource_repository: IResourceRepository,
        assignment_repository: IAssignmentRepository,
        audit_repository: IAuditEventRepository,
        assignment_service: AssignmentService
    ):
        """Initialize use case with repositories and services."""
        self.incident_repository = incident_repository
        self.resource_repository = resource_repository
        self.assignment_repository = assignment_repository
        self.audit_repository = audit_repository
        self.assignment_service = assignment_service
    
    def execute(self, request: AssignResourcesRequest) -> AssignResourcesResponse:
        """
        Execute the use case.
        
        Args:
            request: Assign resources request
            
        Returns:
            Assignment response with details
            
        Raises:
            ValueError: If incident not found or validation fails
        """
        # Load incident
        incident = self.incident_repository.get_by_id(request.incident_id)
        if not incident:
            raise ValueError(f"Incident {request.incident_id} not found")
        
        # Determine required resources
        requirements = self.assignment_service.get_required_resources(
            incident.type,
            incident.severity
        )
        
        assignments_made: List[Assignment] = []
        resources_with_distance: List[ResourceWithDistance] = []
        warnings: List[str] = []
        
        # For each resource type, find and assign nearest available
        for resource_type, count in requirements.items():
            if count == 0:
                continue
            
            # Get available resources of this type
            available = self.resource_repository.get_all(
                resource_type=resource_type,
                status=ResourceStatus.AVAILABLE
            )
            
            # Find nearest
            nearest = self.assignment_service.find_nearest_resources(
                available,
                incident.location,
                count
            )
            
            # Check if we got enough
            if len(nearest) < count:
                warnings.append(
                    f"Only {len(nearest)} {resource_type.value} unit(s) available, "
                    f"{count} required"
                )
            
            # Create assignments
            for resource_with_dist in nearest:
                resource = resource_with_dist.resource
                
                # Create assignment entity
                assignment = Assignment(
                    incident_id=incident.id,
                    resource_id=resource.id,
                    distance_km=resource_with_dist.distance_km,
                    estimated_time_min=resource_with_dist.estimated_time_min,
                    created_by=request.actor,
                    updated_by=request.actor
                )
                
                # Persist assignment
                assignment = self.assignment_repository.create(assignment)
                assignments_made.append(assignment)
                resources_with_distance.append(resource_with_dist)
                
                # Update resource status
                resource.assign(updated_by=request.actor)
                self.resource_repository.update(resource)
                
                # Create audit event for assignment
                audit_event = AuditEvent(
                    actor=request.actor,
                    action=AuditAction.ASSIGN,
                    entity_type=EntityType.ASSIGNMENT,
                    entity_id=assignment.id,
                    description=(
                        f"Assigned {resource.name} ({resource.resource_number}) "
                        f"to incident {incident.incident_number}"
                    ),
                    after_state={
                        "incident_id": incident.id,
                        "resource_id": resource.id,
                        "distance_km": resource_with_dist.distance_km,
                        "estimated_time_min": resource_with_dist.estimated_time_min
                    }
                )
                self.audit_repository.create(audit_event)
        
        # Update incident status to assigned if any resources were assigned
        if assignments_made:
            incident.mark_as_assigned(updated_by=request.actor)
            self.incident_repository.update(incident)
            
            # Create audit event for incident status change
            audit_event = AuditEvent(
                actor=request.actor,
                action=AuditAction.STATUS_CHANGE,
                entity_type=EntityType.INCIDENT,
                entity_id=incident.id,
                description=f"Incident {incident.incident_number} status changed to assigned",
                before_state={"status": "reported"},
                after_state={"status": "assigned"}
            )
            self.audit_repository.create(audit_event)
        
        # Generate explanation
        explanation = self.assignment_service.generate_assignment_explanation(
            incident,
            resources_with_distance,
            warnings
        )
        
        return AssignResourcesResponse(
            incident=incident,
            assignments=assignments_made,
            explanation=explanation,
            warnings=warnings
        )
