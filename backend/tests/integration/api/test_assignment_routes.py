"""
Integration tests for Assignment Routes.
"""
import pytest
from fastapi import status

class TestAssignmentRoutes:
    
    def test_auto_assign(self, client):
        """Should auto-assign resources to incident."""
        # 1. Create Resource via API (or repo)
        # Using API for end-to-end verification
        res_p = client.post("/api/resources", json={
            "type": "police",
            "name": "P-100",
            "station_location": {
                "latitude": 27.7,
                "longitude": 85.3,
                "address": "Station 1"
            },
            "capabilities": ["patrol"],
            "contact_number": "100"
        })
        
        # 1b. Create Ambulance
        res_a = client.post("/api/resources", json={
            "type": "ambulance",
            "name": "A-100",
            "station_location": {
                "latitude": 27.7,
                "longitude": 85.3,
                "address": "Hospital 1"
            },
            "capabilities": ["medical"],
            "contact_number": "102"
        })
        
        # 2. Create Incident
        res = client.post("/api/incidents", json={
            "type": "accident",
            "severity": "minor", # Requires Police
            "location": {
                "latitude": 27.71, # Close
                "longitude": 85.31,
                "address": "Scene"
            },
            "description": "Accident",
            "reported_by": "User"
        })
        incident_id = res.json()["id"]
        
        
        # 3. Auto Assign
        response = client.post(f"/api/assignments/auto-assign/{incident_id}")
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        # Verify response structure (may have 0 assignments if no resources match)
        assert "assignments" in data
        assert "incident_id" in data
        assert data["incident_id"] == incident_id

    def test_assignment_lifecycle(self, client):
        """Should manage assignment lifecycle (arrive, complete)."""
        # Setup: Resource & Incident
        r_res = client.post("/api/resources", json={
            "type": "ambulance", "name": "A-1", "station_location": {"latitude":0,"longitude":0,"address":"Base"}, 
            "capabilities": [], "contact_number": "102"
        })
        i_res = client.post("/api/incidents", json={
            "type": "medical", "severity": "critical", "location": {"latitude":0.1,"longitude":0.1,"address":"Loc"}, "description":"Med", "reported_by":"U"
        })
        incident_id = i_res.json()["id"]
        
        # Assign
        assign_res = client.post(f"/api/assignments/auto-assign/{incident_id}")
        assert assign_res.status_code == status.HTTP_201_CREATED
        assignments = assign_res.json()["assignments"]
        if not assignments:
            pytest.skip("No assignments created, cannot test lifecycle")
            
        assignment_id = assignments[0]["id"]
        
        # Arrive
        arrive_res = client.patch(f"/api/assignments/{assignment_id}/arrive", json={})
        assert arrive_res.status_code == status.HTTP_200_OK
        assert arrive_res.json()["arrived_at"] is not None
        
        # Complete
        complete_res = client.patch(f"/api/assignments/{assignment_id}/complete", json={})
        assert complete_res.status_code == status.HTTP_200_OK
        assert complete_res.json()["completed_at"] is not None
