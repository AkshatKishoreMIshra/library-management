from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
import datetime
from ..database import get_db
from ..models import Book, Membership, Issue

router = APIRouter()

FINE_PER_DAY = 50.0
MAX_BOOKS_PER_MEMBER = 2


class IssueRequest(BaseModel):
    book_serial: int
    membership_id: int
    issue_date: datetime.date
    return_date: datetime.date
    remarks: Optional[str] = None


class ReturnRequest(BaseModel):
    book_serial: int
    actual_return_date: datetime.date
    fine_paid: bool
    remarks: Optional[str] = None


def _issue_to_dict(i: Issue) -> dict:
    return {
        "id": i.id,
        "book_serial": i.book_serial,
        "book_name": i.book.name,
        "author": i.book.author,
        "membership_id": i.membership_id,
        "member_name": i.member.name,
        "issue_date": str(i.issue_date),
        "return_date": str(i.return_date),
        "actual_return_date": str(i.actual_return_date) if i.actual_return_date else None,
        "fine_calculated": i.fine_calculated,
        "fine_paid": i.fine_paid,
        "remarks": i.remarks,
        "status": i.status,
    }


@router.post("/issue")
def issue_book(data: IssueRequest, db: Session = Depends(get_db)):
    today = datetime.date.today()

    book = db.query(Book).filter(Book.serial_no == data.book_serial).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.status != "Available":
        raise HTTPException(status_code=400, detail="Book is not available")

    member = db.query(Membership).filter(Membership.membership_id == data.membership_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Membership not found")
    if member.status != "Active":
        raise HTTPException(status_code=400, detail="Membership is not active")
    if member.end_date and member.end_date < today:
        raise HTTPException(status_code=400, detail="Membership has expired")

    active_issues = db.query(Issue).filter(
        Issue.membership_id == data.membership_id,
        Issue.status == "Active"
    ).count()
    if active_issues >= MAX_BOOKS_PER_MEMBER:
        raise HTTPException(status_code=400, detail=f"Member already has {MAX_BOOKS_PER_MEMBER} books issued")

    if data.issue_date < today:
        raise HTTPException(status_code=400, detail="Issue date cannot be earlier than today")
    max_return = data.issue_date + datetime.timedelta(days=15)
    if data.return_date > max_return:
        raise HTTPException(status_code=400, detail="Return date cannot exceed 15 days from issue date")

    issue = Issue(
        book_serial=data.book_serial,
        membership_id=data.membership_id,
        issue_date=data.issue_date,
        return_date=data.return_date,
        remarks=data.remarks,
        status="Active"
    )
    book.status = "Issued"
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return {"message": "Book issued successfully", "issue_id": issue.id}


@router.get("/active-issue/{book_serial}")
def get_active_issue(book_serial: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(
        Issue.book_serial == book_serial,
        Issue.status == "Active"
    ).first()
    if not issue:
        raise HTTPException(status_code=404, detail="No active issue found for this book")
    return _issue_to_dict(issue)


@router.post("/return")
def return_book(data: ReturnRequest, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(
        Issue.book_serial == data.book_serial,
        Issue.status == "Active"
    ).first()
    if not issue:
        raise HTTPException(status_code=404, detail="No active issue found for this book")

    days_late = max(0, (data.actual_return_date - issue.return_date).days)
    fine = days_late * FINE_PER_DAY

    if fine > 0 and not data.fine_paid:
        raise HTTPException(status_code=400, detail=f"Fine of ₹{fine:.0f} must be paid before returning")

    issue.actual_return_date = data.actual_return_date
    issue.fine_calculated = fine
    issue.fine_paid = data.fine_paid
    issue.remarks = data.remarks
    issue.status = "Closed"

    book = db.query(Book).filter(Book.serial_no == data.book_serial).first()
    book.status = "Available"

    db.commit()
    return {"message": "Book returned successfully", "fine_paid": fine}
