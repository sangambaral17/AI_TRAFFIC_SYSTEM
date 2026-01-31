"""
Integration tests for Incident Routes.
"""
import pytest
from fastapi import status

class TestIncidentRoutes:
    
    def test_create_incident(self, client):
        """Should create incident via API."""
        payload = {
            "type": "accident",
            "severity": "moderate",
            "location": {
                "latitude": 27.7,
                "longitude": 85.3,
                "address": "Test Location"
            },
            "description": "Test API Incident",
            "reported_by": "API User"
        }
        
        response = client.post("/api/incidents", json=payload)
        
        # Note: If prefix is different in settings, adjustments needed.
        # Check main.py include_router prefix. 
        # main.py uses settings.api_prefix. 
        # Default is likely /api/v1 but checking setting.py would be wise.
        # Assuming /api/v1 for now based on standard practices, if fails will check.
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["type"] == "accident"
        assert data["incident_number"].startswith("INC-")

    def test_get_incident_list(self, client):
        """Should list incidents."""
        # Create one first
        client.post("/api/incidents", json={
            "type": "fire",
            "severity": "critical",
            "location": {"latitude": 27.0, "longitude": 85.0, "address": "fire"},
            "description": "fire",
            "reported_by": "user"
        })
        
        response = client.get("/api/incidents")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["incidents"]) >= 1
        assert data["total"] >= 1

    def test_update_status(self, client):
        """Should update incident status."""
        # Create
        res = client.post("/api/incidents", json={
            "type": "medical", 
            "severity": "minor",
            "location": {"latitude": 27.0, "longitude": 85.0, "address": "med"},
            "description": "med",
            "reported_by": "user"
        })
        incident_id = res.json()["id"]
        
        # Update
        response = client.patch(f"/api/incidents/{incident_id}/status", json={
            "status": "assigned"
        })
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "assigned"
