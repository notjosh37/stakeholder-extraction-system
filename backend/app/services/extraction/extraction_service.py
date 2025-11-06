"""
High-level service for orchestrating document extraction and storage
"""
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.database_models import (
    Document, Communication, Stakeholder, Issue, Commitment, ActionItem,
    CommunicationStakeholder, StakeholderTypeEnum, CommunicationTypeEnum,
    IssueCategoryEnum, IssueSeverityEnum, SentimentEnum
)
from app.schemas.extraction_schemas import ExtractionResult
from app.services.extraction.claude_extractor import extractor
from app.services.ingestion.document_processor import document_processor


class ExtractionService:
    """
    Service for coordinating document processing, extraction, and database storage
    """

    def process_document(self, db: Session, file_path: str, filename: str) -> Communication:
        """
        Process a document end-to-end: extract text, run extraction, save to database

        Args:
            db: Database session
            file_path: Path to uploaded document
            filename: Original filename

        Returns:
            Communication record with all extracted information
        """
        # Step 1: Create document record
        document = Document(
            filename=filename,
            file_path=file_path,
            file_type=document_processor._detect_file_type(file_path),
            file_size=len(open(file_path, 'rb').read()),
            processed=False,
            processing_started_at=datetime.utcnow()
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        try:
            # Step 2: Extract text from document
            extracted_text, metadata = document_processor.extract_text(file_path)
            document.extracted_text = extracted_text
            document.doc_metadata = metadata
            db.commit()

            # Step 3: Run LLM extraction
            extraction_result: ExtractionResult = extractor.extract_information(extracted_text, metadata)

            # Step 4: Save extracted information to database
            communication = self._save_extraction_to_db(db, document, extraction_result)

            # Step 5: Mark document as processed
            document.processed = True
            document.processing_completed_at = datetime.utcnow()
            db.commit()

            return communication

        except Exception as e:
            # Mark document as failed
            document.processing_error = str(e)
            document.processing_completed_at = datetime.utcnow()
            db.commit()
            raise

    def _save_extraction_to_db(
        self,
        db: Session,
        document: Document,
        extraction: ExtractionResult
    ) -> Communication:
        """
        Save extraction result to database with all relationships

        Args:
            db: Database session
            document: Document record
            extraction: Extraction result from Claude

        Returns:
            Communication record
        """
        # Create communication record
        # Convert schema enums to database enums using the lowercase value
        communication = Communication(
            document_id=document.id,
            communication_type=CommunicationTypeEnum(extraction.communication_type.value),
            subject=extraction.subject,
            communication_date=self._parse_date(extraction.date),
            summary=extraction.summary,
            key_points=extraction.key_points,
            overall_sentiment=SentimentEnum(extraction.sentiment.overall_sentiment.value) if extraction.sentiment else None,
            sentiment_confidence=extraction.sentiment.confidence if extraction.sentiment else None,
            concerns_level=extraction.sentiment.concerns_level if extraction.sentiment else None,
            requires_immediate_attention=extraction.requires_immediate_attention,
            contains_grievance=extraction.contains_grievance,
            follow_up_required=extraction.follow_up_required,
            overall_confidence=extraction.overall_confidence,
            full_extraction_result=extraction.model_dump(mode='json')
        )
        db.add(communication)
        db.commit()
        db.refresh(communication)

        # Process stakeholders
        stakeholder_map = {}
        for stakeholder_data in extraction.stakeholders:
            # Try to find existing stakeholder or create new one
            stakeholder = self._get_or_create_stakeholder(db, stakeholder_data)
            stakeholder_map[stakeholder_data.name] = stakeholder

            # Link stakeholder to communication
            comm_stakeholder = CommunicationStakeholder(
                communication_id=communication.id,
                stakeholder_id=stakeholder.id,
                role_in_communication=stakeholder_data.role
            )
            db.add(comm_stakeholder)

        # Process issues
        for issue_data in extraction.issues:
            raised_by_stakeholder = stakeholder_map.get(issue_data.raised_by) if issue_data.raised_by else None

            issue = Issue(
                communication_id=communication.id,
                raised_by_id=raised_by_stakeholder.id if raised_by_stakeholder else None,
                category=IssueCategoryEnum(issue_data.category.value),
                description=issue_data.description,
                severity=IssueSeverityEnum(issue_data.severity.value) if issue_data.severity else None,
                affected_location=issue_data.affected_location,
                supporting_evidence=issue_data.supporting_evidence,
                confidence=issue_data.confidence,
                status="open"
            )
            db.add(issue)

        # Process commitments
        for commitment_data in extraction.commitments:
            commitment = Commitment(
                communication_id=communication.id,
                description=commitment_data.description,
                responsible_party=commitment_data.responsible_party,
                deadline=self._parse_date(commitment_data.deadline),
                deadline_text=commitment_data.deadline,
                verification_method=commitment_data.verification_method,
                confidence=commitment_data.confidence,
                status="pending"
            )
            db.add(commitment)

        # Process action items
        for action_data in extraction.action_items:
            action_item = ActionItem(
                communication_id=communication.id,
                description=action_data.description,
                assignee=action_data.assignee,
                deadline=self._parse_date(action_data.deadline),
                deadline_text=action_data.deadline,
                priority=action_data.priority,
                confidence=action_data.confidence,
                status="pending"
            )
            db.add(action_item)

        db.commit()
        db.refresh(communication)

        return communication

    def _get_or_create_stakeholder(self, db: Session, stakeholder_data) -> Stakeholder:
        """
        Get existing stakeholder or create new one
        Uses name + email for matching
        """
        # Try to find existing stakeholder
        query = db.query(Stakeholder).filter(Stakeholder.name == stakeholder_data.name)

        if stakeholder_data.email:
            existing = query.filter(Stakeholder.email == stakeholder_data.email).first()
            if existing:
                return existing

        # Check by name only
        existing = query.first()
        if existing:
            # Update with new information if available
            if stakeholder_data.email and not existing.email:
                existing.email = stakeholder_data.email
            if stakeholder_data.phone and not existing.phone:
                existing.phone = stakeholder_data.phone
            if stakeholder_data.location and not existing.location:
                existing.location = stakeholder_data.location
            db.commit()
            return existing

        # Create new stakeholder
        stakeholder = Stakeholder(
            name=stakeholder_data.name,
            type=StakeholderTypeEnum(stakeholder_data.type.value),
            organization=stakeholder_data.organization,
            role=stakeholder_data.role,
            email=stakeholder_data.email,
            phone=stakeholder_data.phone,
            location=stakeholder_data.location
        )
        db.add(stakeholder)
        db.commit()
        db.refresh(stakeholder)
        return stakeholder

    def _parse_date(self, date_string: Optional[str]) -> Optional[datetime]:
        """
        Parse date string to datetime object
        Handles various formats
        """
        if not date_string:
            return None

        # Try ISO format first
        try:
            return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            pass

        # Try common formats
        formats = [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%B %d, %Y",
            "%b %d, %Y",
            "%Y-%m-%d %H:%M:%S",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_string, fmt)
            except ValueError:
                continue

        # If all parsing fails, return None
        return None


# Singleton instance
extraction_service = ExtractionService()
