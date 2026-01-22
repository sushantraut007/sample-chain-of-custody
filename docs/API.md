# API Documentation

This document provides detailed information about the Chain of Custody Tracker API.

## Base URL

```
http://localhost:8000/api
```

## Authentication

Most endpoints require JWT authentication. Include the token in the Authorization header:

```
Authorization: Bearer <token>
```

## Endpoints

### Authentication

#### Register User

```
POST /auth/register
```

Request body:
```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "securepassword",
  "full_name": "John Doe",
  "role": "technician"
}
```

Response (201):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "role": "technician",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Login

```
POST /auth/login
```

Request body:
```json
{
  "username": "johndoe",
  "password": "securepassword"
}
```

Response (200):
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "username": "johndoe",
    "email": "user@example.com"
  }
}
```

### Samples

#### List Samples

```
GET /samples
```

Query parameters:
- `page` (int): Page number (default: 1)
- `page_size` (int): Items per page (default: 20, max: 100)
- `search` (string): Search in sample_id, patient_id, barcode
- `status` (string): Filter by status
- `sample_type` (string): Filter by type

Response (200):
```json
{
  "items": [
    {
      "id": "uuid",
      "sample_id": "S-2024-00001",
      "sample_type": "blood",
      "status": "stored",
      "storage_location": "Freezer A",
      "chain_event_count": 3
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "pages": 5
}
```

#### Create Sample

```
POST /samples
```

Request body:
```json
{
  "sample_type": "blood",
  "patient_id": "P-12345",
  "collection_date": "2024-01-01T10:00:00Z",
  "expiry_date": "2024-07-01T00:00:00Z",
  "storage_location": "Freezer A",
  "storage_conditions": "-80°C",
  "container_type": "Cryovial",
  "volume": "5 mL",
  "notes": "Collected for study XYZ"
}
```

Response (201):
```json
{
  "id": "uuid",
  "sample_id": "S-2024-00001",
  "sample_type": "blood",
  "status": "collected",
  ...
}
```

#### Get Sample

```
GET /samples/{id}
```

Response (200):
```json
{
  "id": "uuid",
  "sample_id": "S-2024-00001",
  "sample_type": "blood",
  "status": "stored",
  "patient_id": "P-12345",
  "collection_date": "2024-01-01T10:00:00Z",
  "storage_location": "Freezer A",
  "chain_event_count": 3,
  "is_expired": false
}
```

#### Get Sample QR Code

```
GET /samples/{id}/qr
```

Response: PNG image

#### Get Chain of Custody

```
GET /samples/{id}/chain
```

Response (200):
```json
[
  {
    "id": "uuid",
    "event_type": "collected",
    "to_location": "Collection Site",
    "timestamp": "2024-01-01T10:00:00Z",
    "recorder_name": "John Doe"
  },
  {
    "id": "uuid",
    "event_type": "transferred",
    "from_location": "Collection Site",
    "to_location": "Lab A",
    "timestamp": "2024-01-01T12:00:00Z"
  }
]
```

#### Add Chain Event

```
POST /samples/{id}/events
```

Request body:
```json
{
  "event_type": "transferred",
  "from_location": "Lab A",
  "to_location": "Freezer B",
  "reason": "Long-term storage",
  "temperature": "-80°C",
  "notes": "Sample in good condition"
}
```

#### Generate PDF Report

```
GET /samples/{id}/report
```

Response: PDF file

### Reports

#### Get Statistics

```
GET /reports/statistics
```

Response (200):
```json
{
  "total_samples": 150,
  "by_status": {
    "collected": 10,
    "stored": 100,
    "processing": 20
  },
  "by_type": {
    "blood": 80,
    "urine": 40
  },
  "recent_events_24h": 15,
  "expired_samples": 5
}
```

#### Get Expiring Samples

```
GET /reports/expiring?days=7
```

Response (200):
```json
{
  "count": 3,
  "samples": [
    {
      "id": "uuid",
      "sample_id": "S-2024-00001",
      "expiry_date": "2024-01-08",
      "days_until_expiry": 2
    }
  ]
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Email already registered"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 404 Not Found
```json
{
  "detail": "Sample not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```
