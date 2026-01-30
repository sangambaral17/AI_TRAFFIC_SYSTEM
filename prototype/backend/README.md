# AITMS Phase-1 Prototype - Backend

FastAPI-based REST API for emergency response coordination.

## Overview

This backend provides the core logic for the AITMS demonstration system:
- Incident management
- Resource tracking and assignment
- Rule-based optimization (nearest available resource)
- Complete audit trail
- Real-time status updates

## Technology Stack

- **Python 3.10+**
- **FastAPI** - Modern web framework with auto-generated API docs
- **SQLite** - Zero-configuration database
- **Uvicorn** - ASGI server

## Project Structure

```
backend/
├── main.py                 # FastAPI application and API endpoints
├── database.py             # Database schema and initialization
├── models.py               # Pydantic data models for validation
├── crud.py                 # Database CRUD operations
├── assignment_logic.py     # Rule-based resource assignment
├── mock_data.py            # Nepal-specific mock data generator
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Setup Instructions

### 1. Install Python Dependencies

```bash
cd prototype/backend
pip install -r requirements.txt
```

### 2. Initialize Database with Mock Data

```bash
python mock_data.py
```

This will create:
- SQLite database at `prototype/data/incidents.db`
- 10+ police units across 5 stations
- 5 ambulances across 3 hospitals
- 4 fire units across 2 stations
- 5 sample incidents (historical and active)

### 3. Start the Server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --port 8000
```

The server will start on `http://localhost:8000`

### 4. Access API Documentation

FastAPI provides auto-generated interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Incidents

- `POST /api/incidents` - Create new incident (auto-assigns resources)
- `GET /api/incidents` - List all incidents (filter by status)
- `GET /api/incidents/{id}` - Get incident details with assignments
- `PATCH /api/incidents/{id}/status` - Update incident status
- `GET /api/incidents/stats/summary` - Get dashboard statistics

### Resources

- `GET /api/resources` - List all resources (filter by type/status)
- `GET /api/resources/{id}` - Get resource details
- `PATCH /api/resources/{id}/status` - Update resource status
- `GET /api/resources/available/summary` - Get available resource counts

### Assignments

- `POST /api/assignments` - Manually assign resource to incident
- `GET /api/assignments/incident/{id}` - Get incident assignments

### Audit

- `GET /api/audit` - Get audit logs (default: last 100)

### Utility

- `GET /api/health` - Health check

## Resource Assignment Logic

The system uses **rule-based assignment** (no AI/ML):

### Algorithm

1. Determine required resource types based on incident type and severity
2. Query available resources of each type
3. Calculate distance from each resource to incident (Haversine formula)
4. Sort by distance and select nearest available
5. Create assignment records
6. Update resource status to 'assigned'
7. Update incident status to 'assigned'
8. Log all actions

### Resource Requirements Matrix

| Incident Type | Minor | Moderate | Severe | Critical |
|--------------|-------|----------|--------|----------|
| Accident | 1P, 1A | 1P, 1A | 2P, 2A | 2P, 2A, 1F |
| Fire | 1F | 1F, 1P | 2F, 1P, 1A | 3F, 2P, 2A |
| Medical | 1A | 1A | 2A | 2A, 1P |
| Hazard | 1P | 1P | 2P | 2P, 1F |

*P=Police, A=Ambulance, F=Fire*

### Distance Calculation

Uses Haversine formula for geographic distance:
- Assumes straight-line distance
- In production, would use road network routing
- Average speed: 20 km/h (Kathmandu traffic)
- Adds 2 minutes for dispatch preparation

## Mock Data

All data is simulated for demonstration purposes.

### Kathmandu Valley Locations

**Police Stations:**
- Kathmandu Metropolitan Police (Naxal)
- Koteshwor Police Station
- Balaju Police Station
- Thamel Police Station
- Maharajgunj Police Station

**Hospitals:**
- Bir Hospital (Tundikhel)
- Patan Hospital (Lagankhel)
- Teaching Hospital (Maharajgunj)

**Fire Stations:**
- Kathmandu Fire Brigade HQ (Babar Mahal)
- Balaju Fire Station

### Sample Incidents

- 2 resolved incidents (historical data)
- 1 on-scene incident (fire)
- 1 responding incident (accident)
- 1 newly reported incident (hazard)

## Database Schema

### incidents
- id, incident_number, type, severity, status
- location_address, location_lat, location_lon
- description, reported_by, reported_at, resolved_at
- created_at, updated_at

### resources
- id, resource_number, type, name
- station_name, station_lat, station_lon
- current_lat, current_lon, status
- capabilities, contact_number
- created_at, updated_at

### assignments
- id, incident_id, resource_id
- assigned_at, arrived_at, completed_at
- distance_km, estimated_time_min

### audit_logs
- id, timestamp, user, action
- entity_type, entity_id, details, ip_address

## Development

### Reset Database

To reset and repopulate the database:

```bash
python -c "from database import reset_database; reset_database()"
python mock_data.py
```

### Run Tests

```bash
# Install pytest
pip install pytest pytest-asyncio httpx

# Run tests (when test files are created)
pytest
```

### Enable Debug Logging

```python
# In main.py, change log_level
uvicorn.run("main:app", log_level="debug")
```

## What This Demonstrates

✅ **Complete incident lifecycle** - Report → Assign → Respond → Resolve

✅ **Intelligent resource assignment** - Nearest available, explainable logic

✅ **Real-time coordination** - Status updates visible to all

✅ **Full accountability** - Every action logged and auditable

✅ **Government-ready** - Professional, stable, explainable

## What This Does NOT Do (Phase-1 Scope)

❌ Traffic signal control
❌ Live camera feeds
❌ AI/ML classification (rule-based only)
❌ Real government API integration
❌ Mobile applications
❌ User authentication (simplified for demo)

## Expansion to Production

To move from prototype to production:

1. **Replace mock data** with real incident reports
2. **Add authentication** (JWT, OAuth2)
3. **Integrate with existing systems** (police, ambulance dispatch)
4. **Deploy to cloud** (AWS, Azure, GCP)
5. **Add AI models** for classification and prediction
6. **Implement real-time routing** with traffic data
7. **Add comprehensive monitoring** and alerting

## Troubleshooting

**Database locked error:**
- Close any other connections to the database
- Restart the server

**Port 8000 already in use:**
- Change port: `uvicorn main:app --port 8001`
- Or kill existing process

**Import errors:**
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.10+)

## Support

For questions or issues, contact the development team.

---

*This is a demonstration system for stakeholder validation. All data is simulated.*
