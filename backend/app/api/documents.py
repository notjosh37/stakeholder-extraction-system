"""
API endpoints for document upload and processing
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.services.ingestion.document_processor import document_processor
from app.services.extraction.extraction_service import extraction_service
from app.models.database_models import Document, Communication
from pydantic import BaseModel
from datetime import datetime


router = APIRouter(prefix="/documents", tags=["documents"])


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    upload_date: datetime
    processed: bool
    processing_error: str | None

    class Config:
        from_attributes = True


class CommunicationSummary(BaseModel):
    id: int
    subject: str | None
    communication_type: str
    communication_date: datetime | None
    overall_sentiment: str | None
    requires_immediate_attention: bool
    contains_grievance: bool
    num_issues: int
    num_commitments: int
    num_action_items: int

    class Config:
        from_attributes = True


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a document for processing

    Accepts: PDF, DOCX, TXT, EML files
    """
    # Validate file type
    allowed_extensions = ['.pdf', '.docx', '.doc', '.txt', '.eml', '.msg']
    file_ext = '.' + file.filename.split('.')[-1].lower() if '.' in file.filename else ''

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )

    # Read file content
    content = await file.read()

    # Save file
    file_path = document_processor.save_uploaded_file(content, file.filename)

    # Process document asynchronously (in production, use Celery)
    try:
        communication = extraction_service.process_document(db, file_path, file.filename)

        # Return document info
        document = db.query(Document).filter(Document.id == communication.document_id).first()
        return DocumentResponse.model_validate(document)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@router.get("/", response_model=List[DocumentResponse])
def list_documents(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    List all uploaded documents
    """
    documents = db.query(Document).order_by(Document.upload_date.desc()).offset(skip).limit(limit).all()
    return [DocumentResponse.model_validate(doc) for doc in documents]


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    Get document details
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentResponse.model_validate(document)


@router.get("/{document_id}/text")
def get_document_text(document_id: int, db: Session = Depends(get_db)):
    """
    Get extracted text from document
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return {
        "document_id": document.id,
        "filename": document.filename,
        "extracted_text": document.extracted_text
    }


@router.get("/{document_id}/communication", response_model=CommunicationSummary)
def get_document_communication(document_id: int, db: Session = Depends(get_db)):
    """
    Get communication record for a document
    """
    communication = db.query(Communication).filter(Communication.document_id == document_id).first()
    if not communication:
        raise HTTPException(status_code=404, detail="Communication not found for this document")

    return CommunicationSummary(
        id=communication.id,
        subject=communication.subject,
        communication_type=communication.communication_type.value,
        communication_date=communication.communication_date,
        overall_sentiment=communication.overall_sentiment.value if communication.overall_sentiment else None,
        requires_immediate_attention=communication.requires_immediate_attention,
        contains_grievance=communication.contains_grievance,
        num_issues=len(communication.issues),
        num_commitments=len(communication.commitments),
        num_action_items=len(communication.action_items)
    )
