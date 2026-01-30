"""
Database CRUD operations for AITMS Phase-1 Prototype
"""
import json
from datetime import datetime
from typing import List, Optional
from database import get_connection

# ============================================================================
# INCIDENTS
# ============================================================================

def create_incident(data: dict) -> dict:
    """Create a new incident"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Generate incident number
    cursor.execute("SELECT COUNT(*) as count FROM incidents")
    count = cursor.fetchone()['count']
    incident_number = f"INC-{count + 1:04d}"
    
    cursor.execute("""
        INSERT INTO incidents (
            incident_number, type, severity, status,
            location_address, location_lat, location_lon,
            description, reported_by
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        incident_number,
        data['type'],
        data['severity'],
        'reported',  # Initial status
        data['location_address'],
        data['location_lat'],
        data['location_lon'],
        data['description'],
        data.get('reported_by', 'Dispatcher')
    ))
    
    incident_id = cursor.lastrowid
    conn.commit()
    
    # Log the action
    log_audit(conn, "System", "create", "incident", incident_id, 
              f"Created incident {incident_number}")
    
    conn.close()
    return get_incident(incident_id)

def get_incident(incident_id: int) -> Optional[dict]:
    """Get incident by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM incidents WHERE id = ?", (incident_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_all_incidents(status: Optional[str] = None) -> List[dict]:
    """Get all incidents, optionally filtered by status"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if status:
        cursor.execute("SELECT * FROM incidents WHERE status = ? ORDER BY created_at DESC", (status,))
    else:
        cursor.execute("SELECT * FROM incidents ORDER BY created_at DESC")
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def update_incident_status(incident_id: int, new_status: str, user: str = "Dispatcher") -> dict:
    """Update incident status"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get current status
    cursor.execute("SELECT status FROM incidents WHERE id = ?", (incident_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise ValueError(f"Incident {incident_id} not found")
    
    old_status = row['status']
    
    # Update status
    cursor.execute("""
        UPDATE incidents 
        SET status = ?, 
            updated_at = CURRENT_TIMESTAMP,
            resolved_at = CASE WHEN ? = 'resolved' THEN CURRENT_TIMESTAMP ELSE resolved_at END
        WHERE id = ?
    """, (new_status, new_status, incident_id))
    
    conn.commit()
    
    # Log the action
    log_audit(conn, user, "update_status", "incident", incident_id,
              f"Changed status from {old_status} to {new_status}")
    
    conn.close()
    return get_incident(incident_id)

# ============================================================================
# RESOURCES
# ============================================================================

def get_all_resources(resource_type: Optional[str] = None, status: Optional[str] = None) -> List[dict]:
    """Get all resources, optionally filtered"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM resources WHERE 1=1"
    params = []
    
    if resource_type:
        query += " AND type = ?"
        params.append(resource_type)
    
    if status:
        query += " AND status = ?"
        params.append(status)
    
    query += " ORDER BY type, name"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_resource(resource_id: int) -> Optional[dict]:
    """Get resource by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM resources WHERE id = ?", (resource_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_resource_status(resource_id: int, new_status: str, 
                          lat: Optional[float] = None, 
                          lon: Optional[float] = None,
                          user: str = "System") -> dict:
    """Update resource status and optionally location"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if lat is not None and lon is not None:
        cursor.execute("""
            UPDATE resources 
            SET status = ?, current_lat = ?, current_lon = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_status, lat, lon, resource_id))
    else:
        cursor.execute("""
            UPDATE resources 
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_status, resource_id))
    
    conn.commit()
    
    # Log the action
    log_audit(conn, user, "update_status", "resource", resource_id,
              f"Changed status to {new_status}")
    
    conn.close()
    return get_resource(resource_id)

# ============================================================================
# ASSIGNMENTS
# ============================================================================

def create_assignment(incident_id: int, resource_id: int, 
                     distance_km: Optional[float] = None,
                     estimated_time_min: Optional[int] = None) -> dict:
    """Create resource assignment"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO assignments (incident_id, resource_id, distance_km, estimated_time_min)
        VALUES (?, ?, ?, ?)
    """, (incident_id, resource_id, distance_km, estimated_time_min))
    
    assignment_id = cursor.lastrowid
    conn.commit()
    
    # Update resource status to 'assigned'
    cursor.execute("""
        UPDATE resources SET status = 'assigned', updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (resource_id,))
    conn.commit()
    
    # Log the action
    log_audit(conn, "System", "assign", "assignment", assignment_id,
              f"Assigned resource {resource_id} to incident {incident_id}")
    
    conn.close()
    
    # Return assignment
    cursor = get_connection().cursor()
    cursor.execute("SELECT * FROM assignments WHERE id = ?", (assignment_id,))
    row = cursor.fetchone()
    return dict(row) if row else None

def get_incident_assignments(incident_id: int) -> List[dict]:
    """Get all assignments for an incident with resource details"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            a.*,
            r.resource_number,
            r.type as resource_type,
            r.name as resource_name,
            r.status as resource_status
        FROM assignments a
        JOIN resources r ON a.resource_id = r.id
        WHERE a.incident_id = ?
        ORDER BY a.assigned_at
    """, (incident_id,))
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# ============================================================================
# AUDIT LOGS
# ============================================================================

def log_audit(conn, user: str, action: str, entity_type: str, 
              entity_id: Optional[int] = None, details: Optional[str] = None,
              ip_address: Optional[str] = None):
    """Create audit log entry"""
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO audit_logs (user, action, entity_type, entity_id, details, ip_address)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user, action, entity_type, entity_id, details, ip_address))
    conn.commit()

def get_audit_logs(limit: int = 100) -> List[dict]:
    """Get recent audit logs"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM audit_logs 
        ORDER BY timestamp DESC 
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# ============================================================================
# STATISTICS
# ============================================================================

def get_dashboard_stats() -> dict:
    """Get dashboard statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Incident stats
    cursor.execute("SELECT COUNT(*) as count FROM incidents")
    total_incidents = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM incidents WHERE status != 'resolved'")
    active_incidents = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM incidents WHERE status = 'resolved'")
    resolved_incidents = cursor.fetchone()['count']
    
    # Resource stats
    cursor.execute("SELECT COUNT(*) as count FROM resources")
    total_resources = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM resources WHERE status = 'available'")
    available_resources = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM resources WHERE type = 'police' AND status = 'available'")
    police_available = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM resources WHERE type = 'ambulance' AND status = 'available'")
    ambulance_available = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM resources WHERE type = 'fire' AND status = 'available'")
    fire_available = cursor.fetchone()['count']
    
    conn.close()
    
    return {
        'total_incidents': total_incidents,
        'active_incidents': active_incidents,
        'resolved_incidents': resolved_incidents,
        'total_resources': total_resources,
        'available_resources': available_resources,
        'police_available': police_available,
        'ambulance_available': ambulance_available,
        'fire_available': fire_available
    }
