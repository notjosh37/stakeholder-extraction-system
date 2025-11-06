"""
Pydantic schemas for extracted data structures
"""
from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field, EmailStr


class StakeholderType(str, Enum):
    """Types of stakeholders"""
    COMMUNITY = "community"
    INDIGENOUS = "indigenous"
    NGO = "ngo"
    GOVERNMENT = "government"
    INDUSTRY = "industry"
    ACADEMIC = "academic"
    MEDIA = "media"
    OTHER = "other"


class IssueCategory(str, Enum):
    """Categories of issues raised"""
    ENVIRONMENTAL = "environmental"
    SOCIAL = "social"
    ECONOMIC = "economic"
    REGULATORY = "regulatory"
    HEALTH_SAFETY = "health_safety"
    CULTURAL = "cultural"
    LAND_RIGHTS = "land_rights"
    OTHER = "other"


class IssueSeverity(str, Enum):
    """Severity levels for issues"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SentimentType(str, Enum):
    """Sentiment types"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    CONCERNED = "concerned"
    ANGRY = "angry"
    SUPPORTIVE = "supportive"


class CommunicationType(str, Enum):
    """Types of communication"""
    EMAIL = "email"
    LETTER = "letter"
    MEETING_MINUTES = "meeting_minutes"
    PHONE_CALL = "phone_call"
    SURVEY_RESPONSE = "survey_response"
    PUBLIC_CONSULTATION = "public_consultation"
    GRIEVANCE = "grievance"
    OTHER = "other"


class StakeholderExtracted(BaseModel):
    """Extracted stakeholder information"""
    name: str = Field(..., description="Full name of stakeholder or organization")
    type: StakeholderType = Field(..., description="Type of stakeholder")
    organization: Optional[str] = Field(None, description="Organization name if applicable")
    role: Optional[str] = Field(None, description="Role or title")
    email: Optional[EmailStr] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    location: Optional[str] = Field(None, description="Geographic location or address")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class IssueExtracted(BaseModel):
    """Extracted issue or concern"""
    category: IssueCategory = Field(..., description="Issue category")
    description: str = Field(..., description="Detailed description of the issue")
    severity: Optional[IssueSeverity] = Field(None, description="Assessed severity level")
    affected_location: Optional[str] = Field(None, description="Geographic area affected")
    raised_by: Optional[str] = Field(None, description="Name of stakeholder raising issue")
    supporting_evidence: Optional[str] = Field(None, description="Any evidence or data mentioned")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class CommitmentExtracted(BaseModel):
    """Extracted commitment or agreement"""
    description: str = Field(..., description="What was committed to")
    responsible_party: str = Field(..., description="Who made the commitment")
    deadline: Optional[str] = Field(None, description="Deadline or timeframe mentioned")
    verification_method: Optional[str] = Field(None, description="How it will be verified")
    related_issue: Optional[str] = Field(None, description="Related issue if applicable")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class ActionItemExtracted(BaseModel):
    """Extracted action item"""
    description: str = Field(..., description="Description of action to be taken")
    assignee: Optional[str] = Field(None, description="Person or organization responsible")
    deadline: Optional[str] = Field(None, description="Due date or timeframe")
    priority: Optional[str] = Field(None, description="Priority level if mentioned")
    status: Optional[str] = Field(None, description="Current status if mentioned")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class GeographicReference(BaseModel):
    """Extracted geographic reference"""
    location_name: str = Field(..., description="Name of location")
    location_type: Optional[str] = Field(None, description="Type: site/region/facility/community")
    coordinates: Optional[str] = Field(None, description="Coordinates if mentioned")
    description: Optional[str] = Field(None, description="Context about this location")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class RegulatoryReference(BaseModel):
    """Extracted regulatory or compliance reference"""
    regulation_name: Optional[str] = Field(None, description="Name of regulation/law/permit")
    regulatory_body: Optional[str] = Field(None, description="Governing body or agency")
    requirement: Optional[str] = Field(None, description="Specific requirement mentioned")
    compliance_status: Optional[str] = Field(None, description="Compliance status if mentioned")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class SentimentAnalysis(BaseModel):
    """Sentiment analysis result"""
    overall_sentiment: SentimentType = Field(..., description="Overall sentiment")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Sentiment confidence score")
    key_phrases: Optional[List[str]] = Field(None, description="Key phrases indicating sentiment")
    concerns_level: Optional[str] = Field(None, description="Level of concern expressed: low/medium/high")


class ExtractionResult(BaseModel):
    """Complete extraction result from a communication document"""

    # Metadata
    communication_type: CommunicationType = Field(..., description="Type of communication")
    subject: Optional[str] = Field(None, description="Subject or title")
    date: Optional[str] = Field(None, description="Date of communication")
    participants: Optional[List[str]] = Field(None, description="List of participants")

    # Extracted entities
    stakeholders: List[StakeholderExtracted] = Field(default_factory=list, description="Stakeholders identified")
    issues: List[IssueExtracted] = Field(default_factory=list, description="Issues or concerns raised")
    commitments: List[CommitmentExtracted] = Field(default_factory=list, description="Commitments made")
    action_items: List[ActionItemExtracted] = Field(default_factory=list, description="Action items identified")
    geographic_references: List[GeographicReference] = Field(default_factory=list, description="Locations mentioned")
    regulatory_references: List[RegulatoryReference] = Field(default_factory=list, description="Regulations mentioned")

    # Analysis
    sentiment: Optional[SentimentAnalysis] = Field(None, description="Sentiment analysis")

    # Summary
    summary: Optional[str] = Field(None, description="Brief summary of the communication")
    key_points: Optional[List[str]] = Field(None, description="Key points from the communication")

    # Flags
    requires_immediate_attention: bool = Field(False, description="Whether this requires urgent response")
    contains_grievance: bool = Field(False, description="Whether this contains a formal grievance")
    follow_up_required: bool = Field(False, description="Whether follow-up is needed")

    # Metadata
    extraction_timestamp: datetime = Field(default_factory=datetime.utcnow)
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Overall extraction confidence")

    class Config:
        json_schema_extra = {
            "example": {
                "communication_type": "email",
                "subject": "Concerns about water quality near mining site",
                "date": "2024-11-01",
                "participants": ["John Smith - Community Leader", "Jane Doe - Environmental Manager"],
                "stakeholders": [
                    {
                        "name": "John Smith",
                        "type": "community",
                        "organization": "Riverside Community Council",
                        "role": "Community Leader",
                        "email": "j.smith@riversidecc.org",
                        "location": "Riverside Township",
                        "confidence": 0.95
                    }
                ],
                "issues": [
                    {
                        "category": "environmental",
                        "description": "Community members report unusual color and odor in river water downstream of mining operations",
                        "severity": "high",
                        "affected_location": "Riverside Township, downstream area",
                        "raised_by": "John Smith",
                        "confidence": 0.92
                    }
                ],
                "commitments": [
                    {
                        "description": "Conduct independent water quality testing within 7 days",
                        "responsible_party": "Mining Company Environmental Team",
                        "deadline": "November 8, 2024",
                        "verification_method": "Share test results with community",
                        "confidence": 0.88
                    }
                ],
                "action_items": [
                    {
                        "description": "Schedule community meeting to discuss findings",
                        "assignee": "Jane Doe",
                        "deadline": "November 15, 2024",
                        "priority": "high",
                        "confidence": 0.90
                    }
                ],
                "sentiment": {
                    "overall_sentiment": "concerned",
                    "confidence": 0.87,
                    "key_phrases": ["worried about health", "need immediate action"],
                    "concerns_level": "high"
                },
                "summary": "Community leader raises concerns about water quality changes downstream of mining site, company commits to testing and community consultation",
                "requires_immediate_attention": True,
                "follow_up_required": True,
                "overall_confidence": 0.89
            }
        }
