"""
Rule-based resource assignment logic for AITMS Phase-1 Prototype

This module implements simple, explainable resource assignment based on:
1. Incident type and severity
2. Resource availability
3. Geographic proximity (nearest available)

NO AI/ML - Pure rule-based logic for transparency and government trust.
"""
import math
from typing import List, Dict, Optional
from crud import get_all_resources, create_assignment, get_connection, log_audit

# ============================================================================
# RESOURCE REQUIREMENTS MATRIX
# ============================================================================

RESOURCE_REQUIREMENTS = {
    # Format: (incident_type, severity): {'police': count, 'ambulance': count, 'fire': count}
    ('accident', 'minor'): {'police': 1, 'ambulance': 1, 'fire': 0},
    ('accident', 'moderate'): {'police': 1, 'ambulance': 1, 'fire': 0},
    ('accident', 'severe'): {'police': 2, 'ambulance': 2, 'fire': 0},
    ('accident', 'critical'): {'police': 2, 'ambulance': 2, 'fire': 1},
    
    ('fire', 'minor'): {'police': 0, 'ambulance': 0, 'fire': 1},
    ('fire', 'moderate'): {'police': 1, 'ambulance': 0, 'fire': 1},
    ('fire', 'severe'): {'police': 1, 'ambulance': 1, 'fire': 2},
    ('fire', 'critical'): {'police': 2, 'ambulance': 2, 'fire': 3},
    
    ('medical', 'minor'): {'police': 0, 'ambulance': 1, 'fire': 0},
    ('medical', 'moderate'): {'police': 0, 'ambulance': 1, 'fire': 0},
    ('medical', 'severe'): {'police': 0, 'ambulance': 2, 'fire': 0},
    ('medical', 'critical'): {'police': 1, 'ambulance': 2, 'fire': 0},
    
    ('hazard', 'minor'): {'police': 1, 'ambulance': 0, 'fire': 0},
    ('hazard', 'moderate'): {'police': 1, 'ambulance': 0, 'fire': 0},
    ('hazard', 'severe'): {'police': 2, 'ambulance': 0, 'fire': 0},
    ('hazard', 'critical'): {'police': 2, 'ambulance': 0, 'fire': 1},
}

# ============================================================================
# DISTANCE CALCULATION
# ============================================================================

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two points using Haversine formula
    Returns distance in kilometers
    
    This is a simple geographic distance calculation.
    In production, this would use actual road network routing.
    """
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return round(distance, 2)

def estimate_travel_time(distance_km: float) -> int:
    """
    Estimate travel time in minutes
    
    Assumptions for Kathmandu:
    - Average speed: 20 km/h (accounting for traffic)
    - Add 2 minutes for dispatch and preparation
    
    In production, this would use real-time traffic data.
    """
    avg_speed_kmh = 20
    travel_time = (distance_km / avg_speed_kmh) * 60  # Convert to minutes
    dispatch_time = 2
    
    total_time = int(travel_time + dispatch_time)
    return max(total_time, 3)  # Minimum 3 minutes

# ============================================================================
# RESOURCE ASSIGNMENT LOGIC
# ============================================================================

def get_required_resources(incident_type: str, severity: str) -> Dict[str, int]:
    """
    Determine required resource types and counts based on incident
    
    This is a simple lookup table. In production, this could be enhanced with:
    - Historical data analysis
    - Seasonal patterns
    - Location-specific requirements
    """
    key = (incident_type.lower(), severity.lower())
    requirements = RESOURCE_REQUIREMENTS.get(key, {'police': 1, 'ambulance': 1, 'fire': 0})
    
    return requirements

def find_nearest_resources(resource_type: str, incident_lat: float, incident_lon: float, 
                          count: int) -> List[Dict]:
    """
    Find nearest available resources of specified type
    
    Algorithm:
    1. Get all available resources of the type
    2. Calculate distance from each to incident
    3. Sort by distance
    4. Return top N resources
    """
    # Get available resources
    available = get_all_resources(resource_type=resource_type, status='available')
    
    if not available:
        return []
    
    # Calculate distances
    resources_with_distance = []
    for resource in available:
        distance = calculate_distance(
            incident_lat, incident_lon,
            resource['current_lat'], resource['current_lon']
        )
        resources_with_distance.append({
            **resource,
            'distance_km': distance,
            'estimated_time_min': estimate_travel_time(distance)
        })
    
    # Sort by distance
    resources_with_distance.sort(key=lambda x: x['distance_km'])
    
    # Return top N
    return resources_with_distance[:count]

def assign_resources_to_incident(incident: Dict) -> Dict:
    """
    Main resource assignment function
    
    Process:
    1. Determine required resource types based on incident type and severity
    2. For each resource type, find nearest available units
    3. Create assignments
    4. Update incident status to 'assigned'
    5. Log all actions
    
    Returns: Summary of assignments made
    """
    incident_id = incident['id']
    incident_type = incident['type']
    severity = incident['severity']
    incident_lat = incident['location_lat']
    incident_lon = incident['location_lon']
    
    # Determine requirements
    requirements = get_required_resources(incident_type, severity)
    
    assignments_made = []
    warnings = []
    
    # Assign each resource type
    for resource_type, count in requirements.items():
        if count == 0:
            continue
        
        # Find nearest available resources
        nearest = find_nearest_resources(resource_type, incident_lat, incident_lon, count)
        
        if len(nearest) < count:
            warnings.append(
                f"Only {len(nearest)} {resource_type} units available, {count} required"
            )
        
        # Create assignments
        for resource in nearest:
            assignment = create_assignment(
                incident_id=incident_id,
                resource_id=resource['id'],
                distance_km=resource['distance_km'],
                estimated_time_min=resource['estimated_time_min']
            )
            
            assignments_made.append({
                'resource_type': resource_type,
                'resource_number': resource['resource_number'],
                'resource_name': resource['name'],
                'distance_km': resource['distance_km'],
                'estimated_time_min': resource['estimated_time_min']
            })
    
    # Update incident status to 'assigned' if any resources were assigned
    if assignments_made:
        from crud import update_incident_status
        update_incident_status(incident_id, 'assigned', user='System')
    
    return {
        'incident_number': incident['incident_number'],
        'assignments': assignments_made,
        'warnings': warnings,
        'total_assigned': len(assignments_made)
    }

# ============================================================================
# EXPLANATION GENERATION
# ============================================================================

def explain_assignment(incident: Dict, assignment_result: Dict) -> str:
    """
    Generate human-readable explanation of assignment decisions
    
    This is critical for government trust - all decisions must be explainable.
    """
    lines = []
    lines.append(f"Assignment for {incident['incident_number']}:")
    lines.append(f"  Type: {incident['type'].title()}, Severity: {incident['severity'].title()}")
    lines.append(f"  Location: {incident['location_address']}")
    lines.append("")
    
    if assignment_result['assignments']:
        lines.append(f"  Assigned {assignment_result['total_assigned']} resources:")
        for a in assignment_result['assignments']:
            lines.append(f"    • {a['resource_name']} ({a['resource_number']})")
            lines.append(f"      Distance: {a['distance_km']} km, ETA: {a['estimated_time_min']} min")
    else:
        lines.append("  ⚠ No resources could be assigned")
    
    if assignment_result['warnings']:
        lines.append("")
        lines.append("  Warnings:")
        for w in assignment_result['warnings']:
            lines.append(f"    ⚠ {w}")
    
    return "\n".join(lines)
