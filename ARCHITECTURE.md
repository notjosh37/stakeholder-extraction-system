# Architecture Overview

## System Architecture

The Stakeholder Communication Extraction System is built as a modern web application with three main components:

1. **PostgreSQL Database** - Stores all extracted data
2. **FastAPI Backend** - Handles document processing and API
3. **Next.js Frontend** - User interface for uploads and review

## Data Flow

```
User Upload → FastAPI → Document Processor → Claude API → Extraction Service → PostgreSQL
                                                                ↓
Frontend ← REST API ← PostgreSQL
```

### Detailed Flow

1. User uploads document through Next.js frontend
2. FastAPI receives file and saves to disk
3. Document Processor extracts text based on file type
4. Text is sent to Claude API with structured extraction prompt
5. Claude returns structured JSON with extracted entities
6. Extraction Service saves to PostgreSQL with relationships
7. Frontend queries REST API to display results

## Database Schema

### Core Tables

**stakeholders**
- Stores unique stakeholders across all communications
- Tracks contact information and organization
- Used for deduplication

**documents**
- Original uploaded files
- Extracted text and metadata
- Processing status

**communications**
- Main communication records
- Links to document
- Stores extraction results and summary

**issues**
- Issues/concerns extracted from communications
- Categorized and severity-rated
- Tracks resolution status

**commitments**
- Company commitments identified
- Deadline tracking
- Status management

**action_items**
- Specific tasks identified
- Assignee and deadline tracking

**communication_stakeholders**
- Many-to-many relationship between communications and stakeholders

## Backend Architecture

### Service Layer

**document_processor.py**
- Handles file uploads
- Extracts text from PDF, DOCX, email, text
- Returns raw text and metadata

**claude_extractor.py**
- Interfaces with Anthropic Claude API
- Uses structured prompts for extraction
- Returns validated Pydantic models

**extraction_service.py**
- Orchestrates full extraction pipeline
- Saves results to database
- Handles stakeholder deduplication

### API Layer

**documents.py**
- Upload endpoints
- Document listing and retrieval

**communications.py**
- Communication listing with filters
- Issue, commitment, action item queries
- Status updates

**stakeholders.py**
- Stakeholder management
- Communication history per stakeholder
- Statistics

## Frontend Architecture

### Pages

**/** (Home)
- Document upload interface
- Feature overview

**/communications**
- List all communications
- Filtering by sentiment, urgency
- Links to detail views

### API Client

**api.ts**
- Axios-based API client
- Typed requests for all endpoints
- Centralized error handling

## Extraction Process

### Phase 1: Text Extraction

Different handlers for each file type:
- PDF: PyPDF2 for text extraction
- DOCX: python-docx for paragraphs and tables
- Email: Python email library for headers and body
- Text: Direct file reading with encoding detection

### Phase 2: LLM Extraction

Single comprehensive prompt to Claude that extracts:
- Communication metadata (type, date, participants)
- Stakeholders with contact info
- Issues categorized and severity-rated
- Commitments with deadlines
- Action items with assignees
- Geographic references
- Regulatory mentions
- Sentiment analysis
- Summary and key points

### Phase 3: Database Storage

Extraction service:
1. Creates document record
2. Creates communication record
3. Finds or creates stakeholder records (deduplication)
4. Creates related issues, commitments, action items
5. Links everything via foreign keys

## Configuration

Environment variables control:
- Database connection (DATABASE_URL)
- Redis connection (REDIS_URL)
- Anthropic API key (ANTHROPIC_API_KEY)
- Model selection (ANTHROPIC_MODEL)
- Upload limits (MAX_UPLOAD_SIZE)
- Confidence thresholds (EXTRACTION_CONFIDENCE_THRESHOLD)

## Deployment

### Docker Compose

Three services:
1. **postgres** - PostgreSQL 15
2. **redis** - Redis 7
3. **backend** - FastAPI app
4. **frontend** - Next.js app

All services connected via Docker network.
Volumes for data persistence.

### Database Migrations

Alembic manages schema changes:
- Initial migration creates all tables
- Future migrations handle schema evolution
- Automatic on container startup

## Security Considerations

- Input validation via Pydantic schemas
- File type restrictions on upload
- SQL injection prevention via ORM
- No authentication implemented (add as needed)

## Performance Optimization

- Database indexes on frequently queried fields
- JSONB for flexible storage of full extraction results
- Connection pooling for database
- Async processing via Celery (infrastructure ready)

## Extensibility

Easy to add:
- New document types (add handler to document_processor)
- New extraction fields (update schemas and prompt)
- New endpoints (add to API routers)
- Authentication (add middleware)
- Additional LLM providers (implement extractor interface)

## Monitoring

Current state:
- Application logs to stdout
- Database logs to stdout

Ready to add:
- Prometheus metrics
- Grafana dashboards
- Error tracking (Sentry)
- Performance monitoring
