# Stakeholder Communication Extraction System

An intelligent system for extracting, structuring, and analyzing stakeholder communication records for natural resource companies.

## Overview

This application automatically processes various forms of stakeholder communications (emails, letters, meeting notes, reports) and extracts structured information including:

- Stakeholder identification and classification
- Issues and concerns raised
- Commitments and agreements
- Action items and deadlines
- Sentiment analysis
- Geographic references
- Regulatory compliance mentions

## Tech Stack

### Backend

- **Python 3.11+** - Core language
- **FastAPI** - REST API framework
- **PostgreSQL 15+** - Primary database with JSONB support for all storage
- **SQLAlchemy 2.0** - ORM
- **Celery + Redis** - Async task processing
- **Anthropic Claude API** - LLM for extraction
- **PyPDF2, python-docx** - Document processing

### Frontend

- **Next.js 14+** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Axios** - API client
- **date-fns** - Date formatting

### Infrastructure

- **Docker + Docker Compose** - Containerization
- **PostgreSQL** - Database
- **Redis** - Task queue

## Project Structure

```
stakeholder-extraction/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # API routes
│   │   ├── core/              # Config, security, dependencies
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic
│   │   │   ├── extraction/    # LLM extraction services
│   │   │   ├── ingestion/     # Document processing
│   │   │   └── validation/    # Quality assurance
│   │   ├── workers/           # Celery tasks
│   │   └── main.py
│   ├── alembic/               # Database migrations
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Next.js frontend
│   ├── src/
│   │   ├── app/               # App router pages
│   │   ├── components/        # React components
│   │   ├── lib/               # Utilities
│   │   └── types/             # TypeScript types
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── airflow/                    # Airflow DAGs
├── docker-compose.yml
└── README.md
```

## Features

### Document Ingestion

- Support for multiple formats (PDF, DOCX, email, text)
- Web-based upload interface
- Batch processing capability

### Information Extraction

- Stakeholder entity recognition
- Issue categorization (environmental, social, economic, regulatory)
- Commitment tracking with deadlines
- Action item extraction
- Sentiment analysis
- Geographic entity recognition

### Data Management

- Structured storage in PostgreSQL with full audit trail
- Deduplication and entity resolution
- Full-text search using SQL queries

### Dashboard & Reporting

- Real-time extraction monitoring
- Stakeholder relationship visualization
- Issue tracking and trend analysis
- Commitment deadline tracking

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Anthropic API key

For local development:

- Node.js 18+
- Python 3.11+

### Quick Start

1. Clone the repository

2. Copy environment variables:

   ```bash
   cp .env.example .env
   ```

3. Add your Anthropic API key to `.env`:
   - Set `ANTHROPIC_API_KEY` to your API key
   - Set `ANTHROPIC_MODEL` to `claude-haiku-4-5-20251001` or your preferred model

4. Start all services:

   ```bash
   docker-compose up -d
   ```

   The backend will automatically:
   - Run database migrations
   - Create required enum types
   - Start the API server on port 8000

5. Test document upload:

   ```bash
   curl -X POST http://localhost:8000/api/v1/documents/upload \
     -F "file=@sample_communication.txt"
   ```

6. Access the application:
   - Frontend: <http://localhost:3000>
   - Backend API: <http://localhost:8000>
   - API Docs: <http://localhost:8000/docs>
   - Database: localhost:5432 (postgres/postgres)

## Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

### Database Migrations

```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## API Documentation

Once running, access the interactive API documentation at:

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

## Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

See [STAKEHOLDER_TEST_REPORT.md](STAKEHOLDER_TEST_REPORT.md) for comprehensive stakeholder page testing results.

## Frontend Documentation

See [FRONTEND_GUIDE.md](FRONTEND_GUIDE.md) for complete documentation on:
- All frontend pages and features
- UI component library
- API integration
- Design system
- Usage examples

## Development Roadmap

See [ROADMAP.md](ROADMAP.md) for detailed development plans, feature priorities, and implementation timelines.

**Current Status**: Frontend pages complete and tested
- Home page with document upload
- Communications list and detail pages
- Stakeholders list and detail pages
- Commitments dashboard with status management
- Complete UI component library

**Next Phase**: Production Readiness (Weeks 1-4)
- Implementing async processing with Celery
- Adding authentication and authorization
- Building validation and quality control systems
- Adding edit capabilities for all entities

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.
