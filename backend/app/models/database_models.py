"""
SQLAlchemy database models for stakeholder communication system
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, DateTime, Boolean, Float, Text, Enum as SQLEnum, ForeignKey, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import enum


class Base(DeclarativeBase):
    pass


class StakeholderTypeEnum(str, enum.Enum):
    COMMUNITY = "community"
    INDIGENOUS = "indigenous"
    NGO = "ngo"
    GOVERNMENT = "government"
    INDUSTRY = "industry"
    ACADEMIC = "academic"
    MEDIA = "media"
    OTHER = "other"


class CommunicationTypeEnum(str, enum.Enum):
    EMAIL = "email"
    LETTER = "letter"
    MEETING_MINUTES = "meeting_minutes"
    PHONE_CALL = "phone_call"
    SURVEY_RESPONSE = "survey_response"
    PUBLIC_CONSULTATION = "public_consultation"
    GRIEVANCE = "grievance"
    OTHER = "other"


class IssueCategoryEnum(str, enum.Enum):
    ENVIRONMENTAL = "environmental"
    SOCIAL = "social"
    ECONOMIC = "economic"
    REGULATORY = "regulatory"
    HEALTH_SAFETY = "health_safety"
    CULTURAL = "cultural"
    LAND_RIGHTS = "land_rights"
    OTHER = "other"


class IssueSeverityEnum(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SentimentEnum(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    CONCERNED = "concerned"
    ANGRY = "angry"
    SUPPORTIVE = "supportive"


class CommitmentStatusEnum(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class Stakeholder(Base):
    """Stakeholder entity"""
    __tablename__ = "stakeholders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    type: Mapped[StakeholderTypeEnum] = mapped_column(SQLEnum(StakeholderTypeEnum, values_callable=lambda x: [e.value for e in x]), nullable=False, index=True)
    organization: Mapped[Optional[str]] = mapped_column(String(255))
    role: Mapped[Optional[str]] = mapped_column(String(255))
    email: Mapped[Optional[str]] = mapped_column(String(255))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    location: Mapped[Optional[str]] = mapped_column(String(500))

    # Metadata
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Additional info stored as JSON
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON)

    # Relationships
    communications = relationship("CommunicationStakeholder", back_populates="stakeholder")
    issues_raised = relationship("Issue", back_populates="raised_by_stakeholder")


class Document(Base):
    """Original uploaded document"""
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    filename: Mapped[str] = mapped_column(String(500), nullable=False)
    file_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer)
    upload_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # Processing status
    processed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    processing_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    processing_error: Mapped[Optional[str]] = mapped_column(Text)

    # Extracted text
    extracted_text: Mapped[Optional[str]] = mapped_column(Text)

    # Document metadata
    doc_metadata: Mapped[Optional[dict]] = mapped_column(JSON)

    # Relationships
    communication = relationship("Communication", back_populates="document", uselist=False)


class Communication(Base):
    """Communication record with extracted information"""
    __tablename__ = "communications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_id: Mapped[int] = mapped_column(Integer, ForeignKey("documents.id"), nullable=False)

    # Basic info
    communication_type: Mapped[CommunicationTypeEnum] = mapped_column(SQLEnum(CommunicationTypeEnum, values_callable=lambda x: [e.value for e in x]), nullable=False, index=True)
    subject: Mapped[Optional[str]] = mapped_column(String(500))
    communication_date: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)

    # Extracted content
    summary: Mapped[Optional[str]] = mapped_column(Text)
    key_points: Mapped[Optional[list]] = mapped_column(JSON)

    # Sentiment
    overall_sentiment: Mapped[Optional[SentimentEnum]] = mapped_column(SQLEnum(SentimentEnum, values_callable=lambda x: [e.value for e in x]), index=True)
    sentiment_confidence: Mapped[Optional[float]] = mapped_column(Float)
    concerns_level: Mapped[Optional[str]] = mapped_column(String(20))

    # Flags
    requires_immediate_attention: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    contains_grievance: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    follow_up_required: Mapped[bool] = mapped_column(Boolean, default=False, index=True)

    # Extraction metadata
    extraction_timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    overall_confidence: Mapped[float] = mapped_column(Float, nullable=False)

    # Full extraction result stored as JSON
    full_extraction_result: Mapped[dict] = mapped_column(JSON, nullable=False)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    reviewed_by: Mapped[Optional[str]] = mapped_column(String(255))
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relationships
    document = relationship("Document", back_populates="communication")
    stakeholders = relationship("CommunicationStakeholder", back_populates="communication")
    issues = relationship("Issue", back_populates="communication")
    commitments = relationship("Commitment", back_populates="communication")
    action_items = relationship("ActionItem", back_populates="communication")


class CommunicationStakeholder(Base):
    """Many-to-many relationship between communications and stakeholders"""
    __tablename__ = "communication_stakeholders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    communication_id: Mapped[int] = mapped_column(Integer, ForeignKey("communications.id"), nullable=False)
    stakeholder_id: Mapped[int] = mapped_column(Integer, ForeignKey("stakeholders.id"), nullable=False)

    # Role in this specific communication
    role_in_communication: Mapped[Optional[str]] = mapped_column(String(100))

    # Relationships
    communication = relationship("Communication", back_populates="stakeholders")
    stakeholder = relationship("Stakeholder", back_populates="communications")


class Issue(Base):
    """Extracted issue or concern"""
    __tablename__ = "issues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    communication_id: Mapped[int] = mapped_column(Integer, ForeignKey("communications.id"), nullable=False)
    raised_by_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("stakeholders.id"))

    # Issue details
    category: Mapped[IssueCategoryEnum] = mapped_column(SQLEnum(IssueCategoryEnum, values_callable=lambda x: [e.value for e in x]), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[Optional[IssueSeverityEnum]] = mapped_column(SQLEnum(IssueSeverityEnum, values_callable=lambda x: [e.value for e in x]), index=True)
    affected_location: Mapped[Optional[str]] = mapped_column(String(500))
    supporting_evidence: Mapped[Optional[str]] = mapped_column(Text)

    # Status tracking
    status: Mapped[str] = mapped_column(String(50), default="open", index=True)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Extraction metadata
    confidence: Mapped[float] = mapped_column(Float, nullable=False)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    communication = relationship("Communication", back_populates="issues")
    raised_by_stakeholder = relationship("Stakeholder", back_populates="issues_raised")


class Commitment(Base):
    """Extracted commitment or agreement"""
    __tablename__ = "commitments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    communication_id: Mapped[int] = mapped_column(Integer, ForeignKey("communications.id"), nullable=False)

    # Commitment details
    description: Mapped[str] = mapped_column(Text, nullable=False)
    responsible_party: Mapped[str] = mapped_column(String(255), nullable=False)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)
    deadline_text: Mapped[Optional[str]] = mapped_column(String(500))
    verification_method: Mapped[Optional[str]] = mapped_column(Text)

    # Status tracking
    status: Mapped[CommitmentStatusEnum] = mapped_column(
        SQLEnum(CommitmentStatusEnum, values_callable=lambda x: [e.value for e in x]),
        default=CommitmentStatusEnum.PENDING,
        nullable=False,
        index=True
    )
    completion_notes: Mapped[Optional[str]] = mapped_column(Text)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Extraction metadata
    confidence: Mapped[float] = mapped_column(Float, nullable=False)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    communication = relationship("Communication", back_populates="commitments")


class ActionItem(Base):
    """Extracted action item"""
    __tablename__ = "action_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    communication_id: Mapped[int] = mapped_column(Integer, ForeignKey("communications.id"), nullable=False)

    # Action item details
    description: Mapped[str] = mapped_column(Text, nullable=False)
    assignee: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)
    deadline_text: Mapped[Optional[str]] = mapped_column(String(500))
    priority: Mapped[Optional[str]] = mapped_column(String(20), index=True)

    # Status tracking
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False, index=True)
    completion_notes: Mapped[Optional[str]] = mapped_column(Text)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Extraction metadata
    confidence: Mapped[float] = mapped_column(Float, nullable=False)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    communication = relationship("Communication", back_populates="action_items")
