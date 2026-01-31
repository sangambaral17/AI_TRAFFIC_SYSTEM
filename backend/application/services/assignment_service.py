"""
Assignment Service - Domain Service for Resource Assignment Logic

Encapsulates the business logic for determining and assigning resources
to incidents based on type, severity, and proximity.
"""
from typing import List, Dict, Tuple
from dataclasses import dataclass

from ...domain.entities.incident import Incident
from ...domain.entities.resource import Resource
from ...domain.value_objects.status import IncidentType, Severity, ResourceType, ResourceStatus
from ...domain.value_objects.location import Location


# Resource Requirements Matrix
# Defines how many of each resource type is needed based on incident type and severity
RESOURCE_REQUIREMENTS: Dict[Tuple[IncidentType, Severity], Dict[ResourceType, int]] = {
    # Accidents
    (IncidentType.ACCIDENT, Severity.MINOR): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 1,
        ResourceType.FIRE: 0
    },
    (IncidentType.ACCIDENT, Severity.MODERATE): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 1,
        ResourceType.FIRE: 0
    },
    (IncidentType.ACCIDENT, Severity.SEVERE): {
        ResourceType.POLICE: 2,
        ResourceType.AMBULANCE: 2,
        ResourceType.FIRE: 0
    },
    (IncidentType.ACCIDENT, Severity.CRITICAL): {
        ResourceType.POLICE: 2,
        ResourceType.AMBULANCE: 2,
        ResourceType.FIRE: 1
    },
    
    # Fire
    (IncidentType.FIRE, Severity.MINOR): {
        ResourceType.POLICE: 0,
        ResourceType.AMBULANCE: 0,
        ResourceType.FIRE: 1
    },
    (IncidentType.FIRE, Severity.MODERATE): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 0,
        ResourceType.FIRE: 1
    },
    (IncidentType.FIRE, Severity.SEVERE): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 1,
        ResourceType.FIRE: 2
    },
    (IncidentType.FIRE, Severity.CRITICAL): {
        ResourceType.POLICE: 2,
        ResourceType.AMBULANCE: 2,
        ResourceType.FIRE: 3
    },
    
    # Medical
    (IncidentType.MEDICAL, Severity.MINOR): {
        ResourceType.POLICE: 0,
        ResourceType.AMBULANCE: 1,
        ResourceType.FIRE: 0
    },
    (IncidentType.MEDICAL, Severity.MODERATE): {
        ResourceType.POLICE: 0,
        ResourceType.AMBULANCE: 1,
        ResourceType.FIRE: 0
    },
    (IncidentType.MEDICAL, Severity.SEVERE): {
        ResourceType.POLICE: 0,
        ResourceType.AMBULANCE: 2,
        ResourceType.FIRE: 0
    },
    (IncidentType.MEDICAL, Severity.CRITICAL): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 2,
        ResourceType.FIRE: 0
    },
    
    # Hazard
    (IncidentType.HAZARD, Severity.MINOR): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 0,
        ResourceType.FIRE: 0
    },
    (IncidentType.HAZARD, Severity.MODERATE): {
        ResourceType.POLICE: 1,
        ResourceType.AMBULANCE: 0,
        ResourceType.FIRE: 0
    },
    (IncidentType.HAZARD, Severity.SEVERE): {
        ResourceType.POLICE: 2,
        ResourceType.AMBULANCE: 0,
        ResourceType.FIRE: 0
    },
    (IncidentType.HAZARD, Severity.CRITICAL): {
        ResourceType.POLICE: 2,
        ResourceType.AMBULANCE: 0,
        ResourceType.FIRE: 1
    },
}


@dataclass
class ResourceWithDistance:
    """Resource with calculated distance to incident."""
    resource: Resource
    distance_km: float
    estimated_time_min: int


class AssignmentService:
    """
    Domain service for resource assignment logic.
    
    This service encapsulates the business rules for:
    - Determining required resources based on incident type/severity
    - Finding nearest available resources
    - Calculating travel time estimates
    - Generating explainable assignment decisions
    """
    
    # Average speed in Kathmandu traffic (km/h)
    AVERAGE_SPEED_KMH = 20
    
    # Dispatch preparation time (minutes)
    DISPATCH_TIME_MIN = 2
    
    # Minimum response time (minutes)
    MIN_RESPONSE_TIME_MIN = 3
    
    @staticmethod
    def get_required_resources(
        incident_type: IncidentType,
        severity: Severity
    ) -> Dict[ResourceType, int]:
        """
        Determine required resource types and counts.
        
        Args:
            incident_type: Type of incident
            severity: Severity level
            
        Returns:
            Dictionary mapping resource type to required count
        """
        key = (incident_type, severity)
        requirements = RESOURCE_REQUIREMENTS.get(key, {
            ResourceType.POLICE: 1,
            ResourceType.AMBULANCE: 1,
            ResourceType.FIRE: 0
        })
        
        return requirements
    
    @staticmethod
    def estimate_travel_time(distance_km: float) -> int:
        """
        Estimate travel time in minutes.
        
        Args:
            distance_km: Distance in kilometers
            
        Returns:
            Estimated time in minutes
        """
        travel_time = (distance_km / AssignmentService.AVERAGE_SPEED_KMH) * 60
        total_time = int(travel_time + AssignmentService.DISPATCH_TIME_MIN)
        
        return max(total_time, AssignmentService.MIN_RESPONSE_TIME_MIN)
    
    @staticmethod
    def find_nearest_resources(
        available_resources: List[Resource],
        incident_location: Location,
        count: int
    ) -> List[ResourceWithDistance]:
        """
        Find nearest available resources to incident location.
        
        Args:
            available_resources: List of available resources
            incident_location: Incident location
            count: Number of resources needed
            
        Returns:
            List of resources with distance information, sorted by distance
        """
        if not available_resources:
            return []
        
        # Calculate distances
        resources_with_distance = []
        for resource in available_resources:
            distance = resource.distance_to(incident_location)
            estimated_time = AssignmentService.estimate_travel_time(distance)
            
            resources_with_distance.append(ResourceWithDistance(
                resource=resource,
                distance_km=distance,
                estimated_time_min=estimated_time
            ))
        
        # Sort by distance
        resources_with_distance.sort(key=lambda x: x.distance_km)
        
        # Return top N
        return resources_with_distance[:count]
    
    @staticmethod
    def generate_assignment_explanation(
        incident: Incident,
        assignments: List[ResourceWithDistance],
        warnings: List[str]
    ) -> str:
        """
        Generate human-readable explanation of assignment decisions.
        
        Args:
            incident: The incident
            assignments: List of assigned resources with distance
            warnings: Any warnings during assignment
            
        Returns:
            Explanation string
        """
        lines = []
        lines.append(f"Assignment for {incident.incident_number}:")
        lines.append(f"  Type: {incident.type.value.title()}, Severity: {incident.severity.value.title()}")
        lines.append(f"  Location: {incident.location.address}")
        lines.append("")
        
        if assignments:
            lines.append(f"  Assigned {len(assignments)} resource(s):")
            for a in assignments:
                lines.append(f"    • {a.resource.name} ({a.resource.resource_number})")
                lines.append(f"      Distance: {a.distance_km} km, ETA: {a.estimated_time_min} min")
        else:
            lines.append("  ⚠ No resources could be assigned")
        
        if warnings:
            lines.append("")
            lines.append("  Warnings:")
            for w in warnings:
                lines.append(f"    ⚠ {w}")
        
        return "\n".join(lines)
