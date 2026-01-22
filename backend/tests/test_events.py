"""
Chain Events API Tests
======================

Unit tests for chain of custody event operations.
"""

import pytest
from datetime import datetime


class TestEventsAPI:
    """Tests for the chain events API endpoints."""
    
    def test_add_chain_event(self, client, auth_headers):
        """Test adding a chain of custody event."""
        # Create a sample first
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
            "storage_location": "Collection Site",
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Add event
        event_data = {
            "event_type": "transferred",
            "from_location": "Collection Site",
            "to_location": "Lab A",
            "reason": "For processing",
        }
        response = client.post(
            f"/api/events/samples/{sample_id}/events",
            json=event_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["event_type"] == "transferred"
        assert data["to_location"] == "Lab A"
    
    def test_get_chain_of_custody(self, client, auth_headers):
        """Test getting complete chain of custody."""
        # Create a sample
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Add multiple events
        events = [
            {"event_type": "received", "to_location": "Reception"},
            {"event_type": "transferred", "to_location": "Lab A"},
            {"event_type": "stored", "to_location": "Freezer 1"},
        ]
        
        for event in events:
            client.post(
                f"/api/events/samples/{sample_id}/events",
                json=event,
                headers=auth_headers
            )
        
        # Get chain
        response = client.get(f"/api/events/samples/{sample_id}/chain")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert data[0]["event_type"] == "received"
        assert data[2]["event_type"] == "stored"
    
    def test_event_updates_sample_status(self, client, auth_headers):
        """Test that adding events updates sample status."""
        # Create a sample
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Add stored event
        event_data = {"event_type": "stored", "to_location": "Freezer 1"}
        client.post(
            f"/api/events/samples/{sample_id}/events",
            json=event_data,
            headers=auth_headers
        )
        
        # Check sample status
        response = client.get(f"/api/samples/{sample_id}")
        
        assert response.status_code == 200
        assert response.json()["status"] == "stored"
    
    def test_event_updates_sample_location(self, client, auth_headers):
        """Test that transfer events update sample location."""
        # Create a sample
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
            "storage_location": "Initial",
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Add transfer event
        event_data = {
            "event_type": "transferred",
            "to_location": "New Location",
        }
        client.post(
            f"/api/events/samples/{sample_id}/events",
            json=event_data,
            headers=auth_headers
        )
        
        # Check sample location
        response = client.get(f"/api/samples/{sample_id}")
        
        assert response.status_code == 200
        assert response.json()["storage_location"] == "New Location"
