"""
AITMS Phase-1 Prototype - FastAPI Backend

Main application file providing REST API for emergency response coordination.
This is a demonstration system using simulated data.
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
import uvicorn

# Import our modules
from models import (
    IncidentCreate, IncidentUpdate, Incident,
    ResourceUpdate, Resource,
    AssignmentCreate, Assignment,
    AuditLog, DashboardStats
)
import crud
from assignment_logic import assign_resources_to_incident, explain_assignment
from database import init_database

# ============================================================================
# APPLICATION SETUP
# ============================================================================

app = FastAPI(
    title="AITMS Phase-1 Prototype API",
    description="AI-Assisted Integrated Traffic Management System - Emergency Response Coordination",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup"""
    init_database()
    print("✓ AITMS Backend Started")
    print("✓ API Documentation: http://localhost:8000/docs")

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AITMS Phase-1 Prototype",
        "version": "1.0.0"
    }

# ============================================================================
# INCIDENT ENDPOINTS
# ============================================================================

@app.post("/api/incidents", response_model=dict)
async def create_incident(incident: IncidentCreate, request: Request):
    """
    Create a new incident and automatically assign resources
    
    Process:
    1. Create incident record
    2. Determine required resources based on type and severity
    3. Find nearest available resources
    4. Create assignments
    5. Return incident with assignment details
    """
    try:
        # Create incident
        new_incident = crud.create_incident(incident.dict())
        
        # Auto-assign resources
        assignment_result = assign_resources_to_incident(new_incident)
        
        # Get updated incident with assignments
        incident_with_assignments = crud.get_incident(new_incident['id'])
        assignments = crud.get_incident_assignments(new_incident['id'])
        
        # Generate explanation
        explanation = explain_assignment(new_incident, assignment_result)
        
        return {
            "incident": incident_with_assignments,
            "assignments": assignments,
            "assignment_summary": assignment_result,
            "explanation": explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/incidents", response_model=List[Incident])
async def get_incidents(status: Optional[str] = None):
    """
    Get all incidents, optionally filtered by status
    
    Query parameters:
    - status: Filter by status (reported, assigned, responding, on_scene, resolved)
    """
    try:
        incidents = crud.get_all_incidents(status=status)
        return incidents
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/incidents/{incident_id}")
async def get_incident(incident_id: int):
    """Get incident details with assigned resources"""
    try:
        incident = crud.get_incident(incident_id)
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")
        
        assignments = crud.get_incident_assignments(incident_id)
        
        return {
            "incident": incident,
            "assignments": assignments
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/api/incidents/{incident_id}/status")
async def update_incident_status(incident_id: int, update: IncidentUpdate):
    """
    Update incident status
    
    Valid status transitions:
    - reported → assigned → responding → on_scene → resolved
    """
    try:
        updated_incident = crud.update_incident_status(
            incident_id, 
            update.status,
            user="Dispatcher"
        )
        return updated_incident
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/incidents/stats/summary", response_model=DashboardStats)
async def get_incident_stats():
    """Get dashboard statistics"""
    try:
        stats = crud.get_dashboard_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# RESOURCE ENDPOINTS
# ============================================================================

@app.get("/api/resources", response_model=List[Resource])
async def get_resources(
    resource_type: Optional[str] = None,
    status: Optional[str] = None
):
    """
    Get all resources, optionally filtered
    
    Query parameters:
    - resource_type: Filter by type (police, ambulance, fire)
    - status: Filter by status (available, assigned, responding, on_scene, unavailable)
    """
    try:
        resources = crud.get_all_resources(resource_type=resource_type, status=status)
        return resources
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/resources/{resource_id}", response_model=Resource)
async def get_resource(resource_id: int):
    """Get resource details"""
    try:
        resource = crud.get_resource(resource_id)
        if not resource:
            raise HTTPException(status_code=404, detail="Resource not found")
        return resource
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/api/resources/{resource_id}/status")
async def update_resource_status(resource_id: int, update: ResourceUpdate):
    """Update resource status and optionally location"""
    try:
        updated_resource = crud.update_resource_status(
            resource_id,
            update.status,
            lat=update.current_lat,
            lon=update.current_lon,
            user="System"
        )
        return updated_resource
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/resources/available/summary")
async def get_available_resources_summary():
    """Get count of available resources by type"""
    try:
        police = len(crud.get_all_resources(resource_type='police', status='available'))
        ambulance = len(crud.get_all_resources(resource_type='ambulance', status='available'))
        fire = len(crud.get_all_resources(resource_type='fire', status='available'))
        
        return {
            'police': police,
            'ambulance': ambulance,
            'fire': fire,
            'total': police + ambulance + fire
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# ASSIGNMENT ENDPOINTS
# ============================================================================

@app.post("/api/assignments", response_model=Assignment)
async def create_assignment(assignment: AssignmentCreate):
    """Manually create resource assignment"""
    try:
        new_assignment = crud.create_assignment(
            incident_id=assignment.incident_id,
            resource_id=assignment.resource_id,
            distance_km=assignment.distance_km,
            estimated_time_min=assignment.estimated_time_min
        )
        return new_assignment
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/assignments")
async def get_all_assignments():
    """Get all assignments"""
    try:
        # This would need a new CRUD function
        return {"message": "Not implemented yet"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/assignments/incident/{incident_id}")
async def get_incident_assignments(incident_id: int):
    """Get all assignments for a specific incident"""
    try:
        assignments = crud.get_incident_assignments(incident_id)
        return assignments
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# AUDIT LOG ENDPOINTS
# ============================================================================

@app.get("/api/audit", response_model=List[AuditLog])
async def get_audit_logs(limit: int = 100):
    """
    Get recent audit logs
    
    Query parameters:
    - limit: Maximum number of logs to return (default: 100)
    """
    try:
        logs = crud.get_audit_logs(limit=limit)
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc)
        }
    )

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("AITMS Phase-1 Prototype Backend")
    print("Emergency Response Coordination System")
    print("=" * 60)
    print("\nStarting server...")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/api/health")
    print("\nPress CTRL+C to stop\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
