from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
import datetime
from ..database import get_db
from ..models import Membership

router = APIRouter()

DURATION_DAYS = {"6 months": 180, "1 year": 365, "2 years": 730}


class MembershipCreate(BaseModel):
    name: str
    contact: str
    address: str
    aadhar: str
    duration: str = "6 months"


class MembershipUpdate(BaseModel):
    action: str  # 'extend' or 'cancel'
    duration: str = "6 months"


class MembershipOut(BaseModel):
    membership_id: int
    name: str
    contact: str
    address: str
    aadhar: str
    start_date: Optional[datetime.date]
    end_date: Optional[datetime.date]
    status: str
    fine_pending: float

    class Config:
        from_attributes = True


@router.get("/", response_model=List[MembershipOut])
def list_memberships(db: Session = Depends(get_db)):
    return db.query(Membership).all()


@router.get("/{membership_id}", response_model=MembershipOut)
def get_membership(membership_id: int, db: Session = Depends(get_db)):
    m = db.query(Membership).filter(Membership.membership_id == membership_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Membership not found")
    return m


@router.post("/", response_model=MembershipOut)
def add_membership(data: MembershipCreate, db: Session = Depends(get_db)):
    start = datetime.date.today()
    days = DURATION_DAYS.get(data.duration, 180)
    end = start + datetime.timedelta(days=days)
    m = Membership(
        name=data.name, contact=data.contact, address=data.address,
        aadhar=data.aadhar, start_date=start, end_date=end, status="Active"
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.put("/{membership_id}", response_model=MembershipOut)
def update_membership(membership_id: int, data: MembershipUpdate, db: Session = Depends(get_db)):
    m = db.query(Membership).filter(Membership.membership_id == membership_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Membership not found")
    if data.action == "cancel":
        m.status = "Inactive"
    elif data.action == "extend":
        days = DURATION_DAYS.get(data.duration, 180)
        base = m.end_date if m.end_date and m.end_date > datetime.date.today() else datetime.date.today()
        m.end_date = base + datetime.timedelta(days=days)
        m.status = "Active"
    db.commit()
    db.refresh(m)
    return m
