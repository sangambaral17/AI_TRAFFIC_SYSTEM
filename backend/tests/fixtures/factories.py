"""
Test data factories for creating domain entities.
"""
from datetime import datetime
from backend.domain.entities.incident import Incident
from backend.domain.entities.resource import Resource
from backend.domain.entities.assignment import Assignment
from backend.domain.entities.audit_event import AuditEvent, AuditAction, EntityType
from backend.domain.value_objects.location import Location
from backend.domain.value_objects.status import (
    IncidentType,
    Severity,
    IncidentStatus,
    ResourceType,
    ResourceStatus
)


class LocationFactory:
    """Factory for creating Location value objects."""
    
    @staticmethod
    def create(
        latitude: float = 27.7172,
        longitude: float = 85.3240,
        address: str = "Test Address, Kathmandu"
    ) -> Location:
        return Location(
            latitude=latitude,
            longitude=longitude,
            address=address
        )


class IncidentFactory:
    """Factory for creating Incident entities."""
    
    @staticmethod
    def create(
        id: int = None,
        incident_number: str = "INC-TEST-001",
        type: IncidentType = IncidentType.ACCIDENT,
        severity: Severity = Severity.MODERATE,
        status: IncidentStatus = IncidentStatus.REPORTED,
        location: Location = None,
        description: str = "Test incident description",
        reported_by: str = "TestUser",
        created_by: str = "TestUser",
        updated_by: str = "TestUser"
    ) -> Incident:
        if location is None:
            location = LocationFactory.create()
        
        return Incident(
            id=id,
            incident_number=incident_number,
            type=type,
            severity=severity,
            status=status,
            location=location,
            description=description,
            reported_by=reported_by,
            reported_at=datetime.utcnow(),
            created_by=created_by,
            updated_by=updated_by
        )


class ResourceFactory:
    """Factory for creating Resource entities."""
    
    @staticmethod
    def create(
        id: int = None,
        resource_number: str = "RES-TEST-001",
        type: ResourceType = ResourceType.POLICE,
        name: str = "Test Police Unit",
        status: ResourceStatus = ResourceStatus.AVAILABLE,
        station_location: Location = None,
        current_location: Location = None,
        capabilities: str = "Test capabilities",
        contact_number: str = "+977-1-4200000",
        created_by: str = "TestUser",
        updated_by: str = "TestUser"
    ) -> Resource:
        if station_location is None:
            station_location = LocationFactory.create()
        if current_location is None:
            current_location = station_location
        
        return Resource(
            id=id,
            resource_number=resource_number,
            type=type,
            name=name,
            status=status,
            station_location=station_location,
            current_location=current_location,
            capabilities=capabilities,
            contact_number=contact_number,
            created_by=created_by,
            updated_by=updated_by
        )


class AssignmentFactory:
    """Factory for creating Assignment entities."""
    
    @staticmethod
    def create(
        id: int = None,
        incident_id: int = 1,
        resource_id: int = 1,
        distance_km: float = 2.5,
        estimated_time_min: int = 10,
        created_by: str = "TestUser",
        updated_by: str = "TestUser"
    ) -> Assignment:
        return Assignment(
            id=id,
            incident_id=incident_id,
            resource_id=resource_id,
            assigned_at=datetime.utcnow(),
            distance_km=distance_km,
            estimated_time_min=estimated_time_min,
            created_by=created_by,
            updated_by=updated_by
        )


class AuditEventFactory:
    """Factory for creating AuditEvent entities."""
    
    @staticmethod
    def create(
        id: int = None,
        actor: str = "TestUser",
        action: AuditAction = AuditAction.CREATE,
        entity_type: EntityType = EntityType.INCIDENT,
        entity_id: int = 1,
        description: str = "Test audit event",
        before_state: dict = None,
        after_state: dict = None,
        ip_address: str = "127.0.0.1"
    ) -> AuditEvent:
        return AuditEvent(
            id=id,
            timestamp=datetime.utcnow(),
            actor=actor,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            before_state=before_state,
            after_state=after_state,
            ip_address=ip_address
        )
