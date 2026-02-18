"""Standalone seed script - run from project root"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from backend.database import SessionLocal, init_db
from backend.models import User, Book, Membership
from backend.auth import hash_password
import datetime

def seed():
    init_db()
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(username="admin", password=hash_password("admin123"), role="Admin", is_active=True))
            print("Created admin user")

        if not db.query(User).filter(User.username == "user").first():
            db.add(User(username="user", password=hash_password("user123"), role="User", is_active=True))
            print("Created regular user")

        if db.query(Book).count() == 0:
            books = [
                Book(name="The Great Gatsby", author="F. Scott Fitzgerald", category="Classic Fiction", type="Book", status="Available", cost=350.0, procurement_date=datetime.date(2023, 1, 15)),
                Book(name="To Kill a Mockingbird", author="Harper Lee", category="Classic Fiction", type="Book", status="Available", cost=420.0, procurement_date=datetime.date(2023, 2, 10)),
                Book(name="1984", author="George Orwell", category="Dystopian", type="Book", status="Available", cost=380.0, procurement_date=datetime.date(2023, 3, 5)),
                Book(name="Harry Potter and the Sorcerer's Stone", author="J.K. Rowling", category="Fantasy", type="Book", status="Available", cost=550.0, procurement_date=datetime.date(2023, 4, 20)),
                Book(name="The Alchemist", author="Paulo Coelho", category="Fiction", type="Book", status="Available", cost=300.0, procurement_date=datetime.date(2023, 5, 12)),
                Book(name="Inception", author="Christopher Nolan", category="Sci-Fi", type="Movie", status="Available", cost=999.0, procurement_date=datetime.date(2023, 6, 1)),
                Book(name="The Dark Knight", author="Christopher Nolan", category="Action", type="Movie", status="Available", cost=899.0, procurement_date=datetime.date(2023, 6, 15)),
                Book(name="Interstellar", author="Christopher Nolan", category="Sci-Fi", type="Movie", status="Available", cost=1099.0, procurement_date=datetime.date(2023, 7, 10)),
            ]
            db.add_all(books)
            print(f"Added {len(books)} books/movies")

        if db.query(Membership).count() == 0:
            members = [
                Membership(name="Rahul Sharma", contact="9876543210", address="123 MG Road, Bangalore", aadhar="1234-5678-9012", start_date=datetime.date(2024, 1, 1), end_date=datetime.date(2026, 12, 31), status="Active"),
                Membership(name="Priya Patel", contact="9876543211", address="456 Park Street, Mumbai", aadhar="2345-6789-0123", start_date=datetime.date(2024, 2, 1), end_date=datetime.date(2027, 1, 31), status="Active"),
            ]
            db.add_all(members)
            print(f"Added {len(members)} memberships")

        db.commit()
        print("\n✅ Database seeded successfully!")
        print("   Admin: admin / admin123")
        print("   User:  user  / user123")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
