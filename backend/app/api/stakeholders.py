"""
API endpoints for stakeholder management
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from app.core.database import get_db
from app.models.database_models import Stakeholder, CommunicationStakeholder, Communication, Issue
from pydantic import BaseModel


router = APIRouter(prefix="/stakeholders", tags=["stakeholders"])


class StakeholderDetail(BaseModel):
    id: int
    name: str
    type: str
    organization: str | None
    role: str | None
    email: str | None
    phone: str | None
    location: str | None
    num_communications: int
    num_issues_raised: int

    class Config:
        from_attributes = True


class StakeholderListItem(BaseModel):
    id: int
    name: str
    type: str
    organization: str | None
    location: str | None

    class Config:
        from_attributes = True


class StakeholderStats(BaseModel):
    total_stakeholders: int
    by_type: dict


@router.get("/", response_model=List[StakeholderListItem])
def list_stakeholders(
    stakeholder_type: Optional[str] = None,
    location: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all stakeholders with optional filters
    """
    query = db.query(Stakeholder)

    if stakeholder_type:
        query = query.filter(Stakeholder.type == stakeholder_type)
    if location:
        query = query.filter(Stakeholder.location.ilike(f"%{location}%"))

    stakeholders = query.order_by(Stakeholder.name).offset(skip).limit(limit).all()

    return [StakeholderListItem.model_validate(s) for s in stakeholders]


@router.get("/stats", response_model=StakeholderStats)
def get_stakeholder_stats(db: Session = Depends(get_db)):
    """
    Get stakeholder statistics
    """
    total = db.query(func.count(Stakeholder.id)).scalar()

    by_type = db.query(
        Stakeholder.type,
        func.count(Stakeholder.id)
    ).group_by(Stakeholder.type).all()

    return StakeholderStats(
        total_stakeholders=total,
        by_type={str(t): count for t, count in by_type}
    )


@router.get("/{stakeholder_id}", response_model=StakeholderDetail)
def get_stakeholder(stakeholder_id: int, db: Session = Depends(get_db)):
    """
    Get detailed stakeholder information
    """
    stakeholder = db.query(Stakeholder).filter(Stakeholder.id == stakeholder_id).first()
    if not stakeholder:
        raise HTTPException(status_code=404, detail="Stakeholder not found")

    num_communications = db.query(func.count(CommunicationStakeholder.id)).filter(
        CommunicationStakeholder.stakeholder_id == stakeholder_id
    ).scalar()

    num_issues = db.query(func.count(Issue.id)).filter(
        Issue.raised_by_id == stakeholder_id
    ).scalar()

    return StakeholderDetail(
        id=stakeholder.id,
        name=stakeholder.name,
        type=stakeholder.type.value,
        organization=stakeholder.organization,
        role=stakeholder.role,
        email=stakeholder.email,
        phone=stakeholder.phone,
        location=stakeholder.location,
        num_communications=num_communications,
        num_issues_raised=num_issues
    )


@router.get("/{stakeholder_id}/communications")
def get_stakeholder_communications(
    stakeholder_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get all communications involving a stakeholder
    """
    stakeholder = db.query(Stakeholder).filter(Stakeholder.id == stakeholder_id).first()
    if not stakeholder:
        raise HTTPException(status_code=404, detail="Stakeholder not found")

    comm_ids = db.query(CommunicationStakeholder.communication_id).filter(
        CommunicationStakeholder.stakeholder_id == stakeholder_id
    ).all()

    comm_ids = [c[0] for c in comm_ids]

    communications = db.query(Communication).filter(
        Communication.id.in_(comm_ids)
    ).order_by(desc(Communication.communication_date)).offset(skip).limit(limit).all()

    return [
        {
            "id": comm.id,
            "subject": comm.subject,
            "communication_type": comm.communication_type.value,
            "communication_date": comm.communication_date,
            "overall_sentiment": comm.overall_sentiment.value if comm.overall_sentiment else None
        }
        for comm in communications
    ]
