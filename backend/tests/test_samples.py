"""
Sample API Tests
================

Unit tests for sample CRUD operations.
"""

import pytest
from datetime import datetime


class TestSamplesAPI:
    """Tests for the samples API endpoints."""
    
    def test_create_sample(self, client, auth_headers):
        """Test creating a new sample."""
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
            "patient_id": "P-12345",
            "storage_location": "Freezer A",
            "storage_conditions": "-80°C",
        }
        
        response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        assert data["sample_type"] == "blood"
        assert data["patient_id"] == "P-12345"
        assert "sample_id" in data
        assert data["sample_id"].startswith("S-")
    
    def test_list_samples(self, client, auth_headers):
        """Test listing samples."""
        # Create a sample first
        sample_data = {
            "sample_type": "urine",
            "collection_date": datetime.now().isoformat(),
        }
        client.post("/api/samples", json=sample_data, headers=auth_headers)
        
        # List samples
        response = client.get("/api/samples")
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert data["total"] >= 1
    
    def test_get_sample(self, client, auth_headers):
        """Test getting a specific sample."""
        # Create a sample
        sample_data = {
            "sample_type": "tissue",
            "collection_date": datetime.now().isoformat(),
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Get sample
        response = client.get(f"/api/samples/{sample_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["sample_id"] == sample_id
        assert data["sample_type"] == "tissue"
    
    def test_update_sample(self, client, auth_headers):
        """Test updating a sample."""
        # Create a sample
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Update sample
        update_data = {
            "storage_location": "Freezer B",
            "status": "stored",
        }
        response = client.put(f"/api/samples/{sample_id}", json=update_data, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["storage_location"] == "Freezer B"
        assert data["status"] == "stored"
    
    def test_delete_sample(self, client, auth_headers):
        """Test soft deleting a sample."""
        # Create a sample
        sample_data = {
            "sample_type": "swab",
            "collection_date": datetime.now().isoformat(),
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Delete sample
        response = client.delete(f"/api/samples/{sample_id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify sample is not returned in list
        list_response = client.get("/api/samples")
        items = list_response.json()["items"]
        assert not any(s["sample_id"] == sample_id for s in items)
    
    def test_sample_not_found(self, client):
        """Test getting a non-existent sample."""
        response = client.get("/api/samples/S-9999-99999")
        
        assert response.status_code == 404
    
    def test_get_sample_qr(self, client, auth_headers):
        """Test generating QR code for a sample."""
        # Create a sample
        sample_data = {
            "sample_type": "blood",
            "collection_date": datetime.now().isoformat(),
        }
        create_response = client.post("/api/samples", json=sample_data, headers=auth_headers)
        sample_id = create_response.json()["sample_id"]
        
        # Get QR code
        response = client.get(f"/api/samples/{sample_id}/qr")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
