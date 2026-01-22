# Sample Chain of Custody Tracker

A production-ready, full-stack application for tracking laboratory samples throughout their lifecycle, ensuring regulatory compliance (FDA, CAP, CLIA) with complete audit trails, QR code scanning, and real-time status monitoring.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)
![FastAPI](https://img.shields.io/badge/fastapi-0.109+-teal.svg)

## Features

- **Sample Management**: Create, update, and track samples with comprehensive metadata
- **Chain of Custody**: Log every custody transfer with timestamps and signatures
- **QR Code System**: Auto-generated QR codes for quick sample lookup
- **Audit Trail**: Immutable log of all actions for compliance
- **PDF Reports**: Generate chain of custody certificates
- **Real-time Dashboard**: Monitor sample status and expiring samples
- **Role-based Access**: Admin, technician, and viewer roles
- **Mobile-friendly**: Responsive design with QR scanner

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy + PostgreSQL
- JWT Authentication
- QR Code Generation
- PDF Report Generation (ReportLab)

### Frontend
- React 18 + TypeScript
- TailwindCSS
- React Query
- React Router
- html5-qrcode

### Infrastructure
- Docker + Docker Compose
- PostgreSQL 15

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Git

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/sushantraut007/sample-chain-of-custody.git
cd sample-chain-of-custody

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Manual Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your database credentials

# Run the server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## API Documentation

Once the backend is running, access the interactive API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Register new user |
| POST | /api/auth/login | Authenticate user |
| GET | /api/samples | List all samples |
| POST | /api/samples | Create new sample |
| GET | /api/samples/{id} | Get sample details |
| GET | /api/samples/{id}/qr | Get sample QR code |
| GET | /api/samples/{id}/chain | Get chain of custody |
| POST | /api/samples/{id}/events | Add custody event |
| GET | /api/samples/{id}/report | Generate PDF report |
| GET | /api/reports/statistics | Dashboard statistics |

## Project Structure

```
sample-chain-of-custody/
├── docker-compose.yml
├── README.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration management
│   │   ├── database.py          # Database setup
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── api/                 # API routes
│   │   ├── services/            # Business logic
│   │   └── utils/               # Utilities
│   └── tests/                   # Unit tests
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── App.tsx              # Main application
│       ├── components/          # Reusable components
│       ├── pages/               # Page components
│       ├── services/            # API services
│       └── contexts/            # React contexts
└── docs/
    └── API.md
```

## Data Models

### Sample
- `sample_id`: Unique identifier (e.g., S-2024-00001)
- `sample_type`: blood, urine, tissue, swab, etc.
- `status`: collected, received, stored, processing, etc.
- `patient_id`: Optional patient reference
- `collection_date`: When sample was collected
- `expiry_date`: Sample expiration
- `storage_location`: Current location
- `storage_conditions`: Temperature requirements

### Chain Event
- `event_type`: collected, received, transferred, stored, etc.
- `from_location`: Source location
- `to_location`: Destination location
- `custodian`: User responsible
- `timestamp`: When event occurred
- `signature`: Digital confirmation

## Running Tests

```bash
cd backend
pytest -v
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | postgresql://... |
| SECRET_KEY | JWT signing key | (required) |
| CORS_ORIGINS | Allowed origins | http://localhost:3000 |
| QR_BASE_URL | Base URL for QR codes | http://localhost:8000 |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Sushant Raut**
- GitHub: [@sushantraut007](https://github.com/sushantraut007)

## Acknowledgments

- FastAPI for the excellent Python web framework
- React Query for data fetching
- TailwindCSS for styling
- ReportLab for PDF generation
