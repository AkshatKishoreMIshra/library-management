from sqlalchemy import Column, Integer, String, Date, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, default="User")  # 'Admin' or 'User'
    is_active = Column(Boolean, default=True)


class Book(Base):
    __tablename__ = "books"
    serial_no = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    author = Column(String, nullable=False)
    category = Column(String)
    type = Column(String, default="Book")  # 'Book' or 'Movie'
    status = Column(String, default="Available")  # 'Available' or 'Issued'
    cost = Column(Float, default=0.0)
    procurement_date = Column(Date)

    issues = relationship("Issue", back_populates="book")


class Membership(Base):
    __tablename__ = "memberships"
    membership_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    contact = Column(String, nullable=False)
    address = Column(String, nullable=False)
    aadhar = Column(String, nullable=False)
    start_date = Column(Date)
    end_date = Column(Date)
    status = Column(String, default="Active")  # 'Active' or 'Inactive'
    fine_pending = Column(Float, default=0.0)

    issues = relationship("Issue", back_populates="member")


class Issue(Base):
    __tablename__ = "issues"
    id = Column(Integer, primary_key=True, autoincrement=True)
    book_serial = Column(Integer, ForeignKey("books.serial_no"), nullable=False)
    membership_id = Column(Integer, ForeignKey("memberships.membership_id"), nullable=False)
    issue_date = Column(Date, nullable=False)
    return_date = Column(Date, nullable=False)
    actual_return_date = Column(Date, nullable=True)
    fine_calculated = Column(Float, default=0.0)
    fine_paid = Column(Boolean, default=False)
    remarks = Column(String, nullable=True)
    status = Column(String, default="Active")  # 'Active' or 'Closed'

    book = relationship("Book", back_populates="issues")
    member = relationship("Membership", back_populates="issues")
