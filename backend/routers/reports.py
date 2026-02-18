from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Book, Membership, Issue
import datetime

router = APIRouter()


@router.get("/books")
def master_books(db: Session = Depends(get_db)):
    return [
        {
            "serial_no": b.serial_no, "name": b.name, "author": b.author,
            "category": b.category, "type": b.type, "status": b.status,
            "cost": b.cost, "procurement_date": str(b.procurement_date) if b.procurement_date else None
        }
        for b in db.query(Book).filter(Book.type == "Book").all()
    ]


@router.get("/movies")
def master_movies(db: Session = Depends(get_db)):
    return [
        {
            "serial_no": b.serial_no, "name": b.name, "author": b.author,
            "category": b.category, "type": b.type, "status": b.status,
            "cost": b.cost, "procurement_date": str(b.procurement_date) if b.procurement_date else None
        }
        for b in db.query(Book).filter(Book.type == "Movie").all()
    ]


@router.get("/memberships")
def master_memberships(db: Session = Depends(get_db)):
    return [
        {
            "membership_id": m.membership_id, "name": m.name, "contact": m.contact,
            "address": m.address, "aadhar": m.aadhar,
            "start_date": str(m.start_date) if m.start_date else None,
            "end_date": str(m.end_date) if m.end_date else None,
            "status": m.status, "fine_pending": m.fine_pending
        }
        for m in db.query(Membership).all()
    ]


@router.get("/active-issues")
def active_issues(db: Session = Depends(get_db)):
    issues = db.query(Issue).filter(Issue.status == "Active").all()
    return [
        {
            "id": i.id, "book_serial": i.book_serial, "book_name": i.book.name,
            "author": i.book.author, "membership_id": i.membership_id,
            "member_name": i.member.name,
            "issue_date": str(i.issue_date),
            "return_date": str(i.return_date),
            "remarks": i.remarks
        }
        for i in issues
    ]


@router.get("/overdue")
def overdue_returns(db: Session = Depends(get_db)):
    today = datetime.date.today()
    issues = db.query(Issue).filter(
        Issue.status == "Active",
        Issue.return_date < today
    ).all()
    return [
        {
            "id": i.id, "book_serial": i.book_serial, "book_name": i.book.name,
            "author": i.book.author, "membership_id": i.membership_id,
            "member_name": i.member.name,
            "issue_date": str(i.issue_date),
            "due_date": str(i.return_date),
            "days_overdue": (today - i.return_date).days,
            "estimated_fine": (today - i.return_date).days * 50
        }
        for i in issues
    ]


@router.get("/all-issues")
def all_issues(db: Session = Depends(get_db)):
    issues = db.query(Issue).all()
    return [
        {
            "id": i.id, "book_serial": i.book_serial, "book_name": i.book.name,
            "author": i.book.author, "membership_id": i.membership_id,
            "member_name": i.member.name,
            "issue_date": str(i.issue_date),
            "return_date": str(i.return_date),
            "actual_return_date": str(i.actual_return_date) if i.actual_return_date else None,
            "fine_calculated": i.fine_calculated, "fine_paid": i.fine_paid,
            "status": i.status, "remarks": i.remarks
        }
        for i in issues
    ]
