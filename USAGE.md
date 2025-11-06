# Usage Guide

## Quick Start

### Running the Application

```bash
# First time setup
./setup.sh

# Or manually
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
docker-compose up -d
```

### Accessing the Application

- Frontend: <http://localhost:3000>
- Backend API: <http://localhost:8000>
- API Documentation: <http://localhost:8000/docs>

## Common Operations

### Uploading Documents

1. Navigate to <http://localhost:3000>
2. Click "Choose File"
3. Select a document (PDF, DOCX, TXT, or EML)
4. Wait for processing (typically 10-30 seconds)
5. Click "View extracted information" to see results

### Viewing Communications

1. Navigate to "Communications" in the top menu
2. Use filters to find specific communications:
   - Filter by sentiment (positive, negative, concerned, etc.)
   - Filter by urgency (requires attention)
   - Filter by grievance status
3. Click on any communication to view full details

### Managing Commitments

View all commitments:
```bash
curl http://localhost:8000/api/v1/communications/commitments/
```

Filter by status:
```bash
curl http://localhost:8000/api/v1/communications/commitments/?status=pending
```

Find overdue commitments:
```bash
curl http://localhost:8000/api/v1/communications/commitments/?overdue=true
```

Update commitment status:
```bash
curl -X PATCH http://localhost:8000/api/v1/communications/commitments/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "completed", "notes": "Completed on schedule"}'
```

### Searching Communications

Search by keyword:
```bash
curl "http://localhost:8000/api/v1/communications/search/?q=water+quality"
```

### Viewing Stakeholders

List all stakeholders:
```bash
curl http://localhost:8000/api/v1/stakeholders/
```

Get stakeholder statistics:
```bash
curl http://localhost:8000/api/v1/stakeholders/stats
```

View stakeholder details and communication history:
```bash
curl http://localhost:8000/api/v1/stakeholders/1
curl http://localhost:8000/api/v1/stakeholders/1/communications
```

## Database Operations

### Access PostgreSQL

```bash
docker-compose exec postgres psql -U postgres -d stakeholder_db
```

Common queries:
```sql
-- Count communications
SELECT COUNT(*) FROM communications;

-- View recent communications
SELECT subject, communication_date, overall_sentiment
FROM communications
ORDER BY communication_date DESC
LIMIT 10;

-- Count issues by category
SELECT category, COUNT(*)
FROM issues
GROUP BY category;

-- Find overdue commitments
SELECT description, responsible_party, deadline
FROM commitments
WHERE status IN ('pending', 'in_progress')
AND deadline < NOW();
```

### Create Database Backup

```bash
docker-compose exec postgres pg_dump -U postgres stakeholder_db > backup.sql
```

### Restore from Backup

```bash
docker-compose exec -T postgres psql -U postgres stakeholder_db < backup.sql
```

## Development Workflow

### Backend Changes

```bash
cd backend

# Make your changes to Python files

# Restart backend to see changes
docker-compose restart backend

# View logs
docker-compose logs -f backend
```

### Frontend Changes

```bash
cd frontend

# Make your changes to TypeScript/React files

# Changes auto-reload in development mode

# View logs
docker-compose logs -f frontend
```

### Database Schema Changes

```bash
cd backend

# Create a new migration
docker-compose exec backend alembic revision --autogenerate -m "Add new field"

# Apply migration
docker-compose exec backend alembic upgrade head

# Rollback migration
docker-compose exec backend alembic downgrade -1
```

## Monitoring

### View All Logs

```bash
docker-compose logs -f
```

### View Service-Specific Logs

```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Check Service Health

```bash
curl http://localhost:8000/health
```

### Monitor Database Connections

```sql
SELECT * FROM pg_stat_activity WHERE datname = 'stakeholder_db';
```

## Troubleshooting

### Backend Won't Start

Check logs:
```bash
docker-compose logs backend
```

Common issues:
- Missing ANTHROPIC_API_KEY in .env
- Database not ready (wait a few seconds and retry)
- Port 8000 already in use

### Frontend Won't Start

Check logs:
```bash
docker-compose logs frontend
```

Common issues:
- Port 3000 already in use
- Backend not accessible

### Database Connection Error

```bash
# Check if postgres is running
docker-compose ps postgres

# Restart postgres
docker-compose restart postgres

# Check postgres logs
docker-compose logs postgres
```

### Extraction Fails

Check:
1. ANTHROPIC_API_KEY is valid
2. API quota not exceeded
3. Document format is supported
4. Document is not corrupted

View detailed error in backend logs:
```bash
docker-compose logs backend | grep ERROR
```

## Production Considerations

Before deploying to production:

1. Change SECRET_KEY in .env
2. Set DEBUG=false
3. Use environment-specific API URLs
4. Add authentication middleware
5. Configure CORS for your domain
6. Set up SSL/TLS
7. Configure backup strategy
8. Set up monitoring and alerting
9. Use managed PostgreSQL service
10. Implement rate limiting

## API Rate Limits

Claude API has rate limits:
- Requests per minute: varies by plan
- Tokens per request: max 4096 (configurable)

Monitor usage in Anthropic Console.

## Data Retention

By default, all data is retained indefinitely. To implement retention:

1. Add cleanup script
2. Archive old communications
3. Delete processed documents after extraction
4. Implement soft deletes for audit trail

## Batch Processing

For bulk uploads, use the API directly:

```python
import requests

files = ['doc1.pdf', 'doc2.pdf', 'doc3.pdf']

for file in files:
    with open(file, 'rb') as f:
        response = requests.post(
            'http://localhost:8000/api/v1/documents/upload',
            files={'file': f}
        )
        print(f"Processed {file}: {response.status_code}")
```

## Exporting Data

Export communications to CSV:

```python
import psycopg2
import csv

conn = psycopg2.connect("postgresql://postgres:postgres@localhost:5432/stakeholder_db")
cur = conn.cursor()

cur.execute("""
    SELECT id, subject, communication_date, overall_sentiment
    FROM communications
""")

with open('communications.csv', 'w') as f:
    writer = csv.writer(f)
    writer.writerow(['ID', 'Subject', 'Date', 'Sentiment'])
    writer.writerows(cur.fetchall())
```
