from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
import datetime
from ..database import get_db
from ..models import Book

router = APIRouter()


class BookCreate(BaseModel):
    name: str
    author: str
    category: Optional[str] = ""
    type: str = "Book"
    cost: float = 0.0
    procurement_date: datetime.date


class BookUpdate(BookCreate):
    pass


class BookOut(BaseModel):
    serial_no: int
    name: str
    author: str
    category: Optional[str]
    type: str
    status: str
    cost: float
    procurement_date: Optional[datetime.date]

    class Config:
        from_attributes = True


@router.get("/", response_model=List[BookOut])
def list_books(type: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Book)
    if type:
        q = q.filter(Book.type == type)
    return q.all()


@router.get("/available")
def available_books(
    name: Optional[str] = None,
    author: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Book).filter(Book.status == "Available")
    if name:
        q = q.filter(Book.name.ilike(f"%{name}%"))
    if author:
        q = q.filter(Book.author.ilike(f"%{author}%"))
    if category:
        q = q.filter(Book.category.ilike(f"%{category}%"))
    books = q.all()
    return [
        {
            "serial_no": b.serial_no, "name": b.name, "author": b.author,
            "category": b.category, "type": b.type, "status": b.status,
            "cost": b.cost,
            "procurement_date": str(b.procurement_date) if b.procurement_date else None
        }
        for b in books
    ]


@router.get("/{serial_no}", response_model=BookOut)
def get_book(serial_no: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.serial_no == serial_no).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.post("/", response_model=BookOut)
def add_book(book: BookCreate, db: Session = Depends(get_db)):
    db_book = Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


@router.put("/{serial_no}", response_model=BookOut)
def update_book(serial_no: int, book: BookUpdate, db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.serial_no == serial_no).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    for k, v in book.model_dump().items():
        setattr(db_book, k, v)
    db.commit()
    db.refresh(db_book)
    return db_book
