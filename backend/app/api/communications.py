"""
API endpoints for communications, issues, commitments, and action items
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.database_models import (
    Communication, Issue, Commitment, ActionItem, Stakeholder,
    CommunicationStakeholder, IssueCategoryEnum, CommitmentStatusEnum
)
from pydantic import BaseModel


router = APIRouter(prefix="/communications", tags=["communications"])


# Response models
class StakeholderInfo(BaseModel):
    id: int
    name: str
    type: str
    organization: str | None
    role: str | None

    class Config:
        from_attributes = True


class IssueInfo(BaseModel):
    id: int
    category: str
    description: str
    severity: str | None
    affected_location: str | None
    status: str
    confidence: float

    class Config:
        from_attributes = True


class CommitmentInfo(BaseModel):
    id: int
    description: str
    responsible_party: str
    deadline: datetime | None
    deadline_text: str | None
    status: str
    confidence: float

    class Config:
        from_attributes = True


class ActionItemInfo(BaseModel):
    id: int
    description: str
    assignee: str | None
    deadline: datetime | None
    priority: str | None
    status: str
    confidence: float

    class Config:
        from_attributes = True


class CommunicationDetail(BaseModel):
    id: int
    document_id: int
    communication_type: str
    subject: str | None
    communication_date: datetime | None
    summary: str | None
    key_points: list | None
    overall_sentiment: str | None
    sentiment_confidence: float | None
    requires_immediate_attention: bool
    contains_grievance: bool
    follow_up_required: bool
    overall_confidence: float
    extraction_timestamp: datetime
    stakeholders: List[StakeholderInfo]
    issues: List[IssueInfo]
    commitments: List[CommitmentInfo]
    action_items: List[ActionItemInfo]

    class Config:
        from_attributes = True


class CommunicationListItem(BaseModel):
    id: int
    subject: str | None
    communication_type: str
    communication_date: datetime | None
    overall_sentiment: str | None
    requires_immediate_attention: bool
    contains_grievance: bool
    num_issues: int
    num_commitments: int

    class Config:
        from_attributes = True


@router.get("/", response_model=List[CommunicationListItem])
def list_communications(
    skip: int = 0,
    limit: int = 50,
    sentiment: Optional[str] = None,
    requires_attention: Optional[bool] = None,
    contains_grievance: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """
    List all communications with optional filters
    """
    query = db.query(Communication)

    # Apply filters
    if sentiment:
        query = query.filter(Communication.overall_sentiment == sentiment)
    if requires_attention is not None:
        query = query.filter(Communication.requires_immediate_attention == requires_attention)
    if contains_grievance is not None:
        query = query.filter(Communication.contains_grievance == contains_grievance)

    communications = query.order_by(desc(Communication.communication_date)).offset(skip).limit(limit).all()

    return [
        CommunicationListItem(
            id=comm.id,
            subject=comm.subject,
            communication_type=comm.communication_type.value,
            communication_date=comm.communication_date,
            overall_sentiment=comm.overall_sentiment.value if comm.overall_sentiment else None,
            requires_immediate_attention=comm.requires_immediate_attention,
            contains_grievance=comm.contains_grievance,
            num_issues=len(comm.issues),
            num_commitments=len(comm.commitments)
        )
        for comm in communications
    ]


@router.get("/{communication_id}", response_model=CommunicationDetail)
def get_communication(communication_id: int, db: Session = Depends(get_db)):
    """
    Get detailed communication information
    """
    communication = db.query(Communication).filter(Communication.id == communication_id).first()
    if not communication:
        raise HTTPException(status_code=404, detail="Communication not found")

    # Build stakeholder list
    stakeholders = []
    for comm_stakeholder in communication.stakeholders:
        stakeholder = comm_stakeholder.stakeholder
        stakeholders.append(StakeholderInfo(
            id=stakeholder.id,
            name=stakeholder.name,
            type=stakeholder.type.value,
            organization=stakeholder.organization,
            role=comm_stakeholder.role_in_communication or stakeholder.role
        ))

    # Build response
    return CommunicationDetail(
        id=communication.id,
        document_id=communication.document_id,
        communication_type=communication.communication_type.value,
        subject=communication.subject,
        communication_date=communication.communication_date,
        summary=communication.summary,
        key_points=communication.key_points,
        overall_sentiment=communication.overall_sentiment.value if communication.overall_sentiment else None,
        sentiment_confidence=communication.sentiment_confidence,
        requires_immediate_attention=communication.requires_immediate_attention,
        contains_grievance=communication.contains_grievance,
        follow_up_required=communication.follow_up_required,
        overall_confidence=communication.overall_confidence,
        extraction_timestamp=communication.extraction_timestamp,
        stakeholders=stakeholders,
        issues=[IssueInfo.model_validate(issue) for issue in communication.issues],
        commitments=[CommitmentInfo.model_validate(c) for c in communication.commitments],
        action_items=[ActionItemInfo.model_validate(a) for a in communication.action_items]
    )


@router.get("/search/", response_model=List[CommunicationListItem])
def search_communications(
    q: str = Query(..., min_length=2),
    db: Session = Depends(get_db)
):
    """
    Search communications by subject or summary
    """
    query = db.query(Communication).filter(
        or_(
            Communication.subject.ilike(f"%{q}%"),
            Communication.summary.ilike(f"%{q}%")
        )
    ).order_by(desc(Communication.communication_date)).limit(50)

    communications = query.all()

    return [
        CommunicationListItem(
            id=comm.id,
            subject=comm.subject,
            communication_type=comm.communication_type.value,
            communication_date=comm.communication_date,
            overall_sentiment=comm.overall_sentiment.value if comm.overall_sentiment else None,
            requires_immediate_attention=comm.requires_immediate_attention,
            contains_grievance=comm.contains_grievance,
            num_issues=len(comm.issues),
            num_commitments=len(comm.commitments)
        )
        for comm in communications
    ]


@router.get("/issues/", response_model=List[IssueInfo])
def list_issues(
    category: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all issues with optional filters
    """
    query = db.query(Issue)

    if category:
        query = query.filter(Issue.category == category)
    if status:
        query = query.filter(Issue.status == status)

    issues = query.order_by(desc(Issue.created_at)).offset(skip).limit(limit).all()
    return [IssueInfo.model_validate(issue) for issue in issues]


@router.get("/commitments/", response_model=List[CommitmentInfo])
def list_commitments(
    status: Optional[str] = None,
    overdue: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all commitments with optional filters
    """
    query = db.query(Commitment)

    if status:
        query = query.filter(Commitment.status == status)

    if overdue:
        now = datetime.utcnow()
        query = query.filter(
            Commitment.deadline < now,
            Commitment.status.in_([CommitmentStatusEnum.PENDING, CommitmentStatusEnum.IN_PROGRESS])
        )

    commitments = query.order_by(Commitment.deadline.asc()).offset(skip).limit(limit).all()
    return [CommitmentInfo.model_validate(c) for c in commitments]


@router.patch("/commitments/{commitment_id}/status")
def update_commitment_status(
    commitment_id: int,
    status: str,
    notes: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Update commitment status
    """
    commitment = db.query(Commitment).filter(Commitment.id == commitment_id).first()
    if not commitment:
        raise HTTPException(status_code=404, detail="Commitment not found")

    try:
        commitment.status = CommitmentStatusEnum(status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")

    if notes:
        commitment.completion_notes = notes

    if status == "completed":
        commitment.completed_at = datetime.utcnow()

    db.commit()

    return {"id": commitment.id, "status": commitment.status.value}


@router.get("/action-items/", response_model=List[ActionItemInfo])
def list_action_items(
    assignee: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all action items with optional filters
    """
    query = db.query(ActionItem)

    if assignee:
        query = query.filter(ActionItem.assignee.ilike(f"%{assignee}%"))
    if status:
        query = query.filter(ActionItem.status == status)

    action_items = query.order_by(ActionItem.deadline.asc()).offset(skip).limit(limit).all()
    return [ActionItemInfo.model_validate(item) for item in action_items]


@router.patch("/action-items/{action_item_id}/status")
def update_action_item_status(
    action_item_id: int,
    status: str,
    notes: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Update action item status
    """
    action_item = db.query(ActionItem).filter(ActionItem.id == action_item_id).first()
    if not action_item:
        raise HTTPException(status_code=404, detail="Action item not found")

    action_item.status = status

    if notes:
        action_item.completion_notes = notes

    if status == "completed":
        action_item.completed_at = datetime.utcnow()

    db.commit()

    return {"id": action_item.id, "status": action_item.status}
