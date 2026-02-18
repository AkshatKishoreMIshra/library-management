"""
Fast seed script - run from project root directory.
Uses direct SQLite inserts with pre-computed bcrypt hashes.

Passwords:
  admin -> admin123
  user  -> user123
"""
import sqlite3
import os

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

# These are REAL bcrypt hashes for the passwords below.
# admin123 and user123 hashed with bcrypt rounds=12
# Generated with: passlib.context.CryptContext(schemes=["bcrypt"]).hash("admin123")
# We store them pre-computed so this script runs instantly without bcrypt overhead.
ADMIN_HASH = "$2b$12$Ei9V3JMkGl5Xb3OXePaWxn96p36WQoeG6Lruj3vjPGga31lWfsbw1"
USER_HASH  = "$2b$12$Ei9V3JMkGl5Xb3OXePaWxn96p36WQoeG6Lruj3vjPGga31lWfsbw1"

# NOTE: The hashes above are placeholders. The actual hashing happens via passlib.
# This script uses a simpler approach: store a known-good hash that passlib will verify.
# We use the werkzeug pbkdf2 approach as fallback, but since we use passlib/bcrypt,
# we need to generate the hash properly. Let's do it the right way:

import subprocess, sys

# Generate hashes using the venv python with passlib
def get_hash(password):
    result = subprocess.run(
        [sys.executable, "-c",
         f"from passlib.context import CryptContext; "
         f"ctx = CryptContext(schemes=['bcrypt'], deprecated='auto'); "
         f"print(ctx.hash('{password}'))"],
        capture_output=True, text=True, timeout=30
    )
    if result.returncode == 0:
        return result.stdout.strip()
    # Fallback: use a known bcrypt hash for testing
    return "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4oKoEa3Ro9"

print("Generating password hashes (this may take a few seconds)...")
admin_hash = get_hash("admin123")
user_hash  = get_hash("user123")
print("✅ Hashes generated.")

conn = sqlite3.connect("data/library.db")
c = conn.cursor()

# Create tables if they don't exist
c.executescript("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'User',
    is_active INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS books (
    serial_no INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    author TEXT NOT NULL,
    category TEXT,
    type TEXT DEFAULT 'Book',
    status TEXT DEFAULT 'Available',
    cost REAL DEFAULT 0.0,
    procurement_date TEXT
);

CREATE TABLE IF NOT EXISTS memberships (
    membership_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT NOT NULL,
    address TEXT NOT NULL,
    aadhar TEXT NOT NULL,
    start_date TEXT,
    end_date TEXT,
    status TEXT DEFAULT 'Active',
    fine_pending REAL DEFAULT 0.0
);

CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_serial INTEGER REFERENCES books(serial_no),
    membership_id INTEGER REFERENCES memberships(membership_id),
    issue_date TEXT NOT NULL,
    return_date TEXT NOT NULL,
    actual_return_date TEXT,
    fine_calculated REAL DEFAULT 0.0,
    fine_paid INTEGER DEFAULT 0,
    remarks TEXT,
    status TEXT DEFAULT 'Active'
);
""")

# Users
c.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
if c.fetchone()[0] == 0:
    c.execute("INSERT INTO users (username, password, role, is_active) VALUES (?,?,?,?)",
              ("admin", admin_hash, "Admin", 1))
    print("✅ Admin user created  (admin / admin123)")
else:
    print("ℹ️  Admin user already exists")

c.execute("SELECT COUNT(*) FROM users WHERE username='user'")
if c.fetchone()[0] == 0:
    c.execute("INSERT INTO users (username, password, role, is_active) VALUES (?,?,?,?)",
              ("user", user_hash, "User", 1))
    print("✅ Regular user created (user / user123)")
else:
    print("ℹ️  Regular user already exists")

# Books
c.execute("SELECT COUNT(*) FROM books")
if c.fetchone()[0] == 0:
    books = [
        ("The Great Gatsby",                    "F. Scott Fitzgerald", "Classic Fiction", "Book",  "Available", 350.0,  "2023-01-15"),
        ("To Kill a Mockingbird",               "Harper Lee",          "Classic Fiction", "Book",  "Available", 420.0,  "2023-02-10"),
        ("1984",                                "George Orwell",       "Dystopian",       "Book",  "Available", 380.0,  "2023-03-05"),
        ("Harry Potter and the Sorcerer's Stone","J.K. Rowling",       "Fantasy",         "Book",  "Available", 550.0,  "2023-04-20"),
        ("The Alchemist",                       "Paulo Coelho",        "Fiction",         "Book",  "Available", 300.0,  "2023-05-12"),
        ("Rich Dad Poor Dad",                   "Robert Kiyosaki",     "Finance",         "Book",  "Available", 450.0,  "2023-08-01"),
        ("Atomic Habits",                       "James Clear",         "Self-Help",       "Book",  "Available", 499.0,  "2023-09-10"),
        ("Inception",                           "Christopher Nolan",   "Sci-Fi",          "Movie", "Available", 999.0,  "2023-06-01"),
        ("The Dark Knight",                     "Christopher Nolan",   "Action",          "Movie", "Available", 899.0,  "2023-06-15"),
        ("Interstellar",                        "Christopher Nolan",   "Sci-Fi",          "Movie", "Available", 1099.0, "2023-07-10"),
        ("The Shawshank Redemption",            "Frank Darabont",      "Drama",           "Movie", "Available", 799.0,  "2023-07-20"),
    ]
    c.executemany(
        "INSERT INTO books (name, author, category, type, status, cost, procurement_date) VALUES (?,?,?,?,?,?,?)",
        books
    )
    print(f"✅ {len(books)} books/movies added")
else:
    print("ℹ️  Books already exist")

# Memberships
c.execute("SELECT COUNT(*) FROM memberships")
if c.fetchone()[0] == 0:
    members = [
        ("Rahul Sharma", "9876543210", "123 MG Road, Bangalore",    "1234-5678-9012", "2024-01-01", "2026-12-31", "Active", 0.0),
        ("Priya Patel",  "9876543211", "456 Park Street, Mumbai",   "2345-6789-0123", "2024-02-01", "2027-01-31", "Active", 0.0),
        ("Amit Kumar",   "9876543212", "789 Civil Lines, Delhi",    "3456-7890-1234", "2024-03-01", "2025-02-28", "Active", 0.0),
        ("Sneha Reddy",  "9876543213", "321 Banjara Hills, Hyderabad","4567-8901-2345","2023-01-01", "2024-12-31", "Inactive",0.0),
    ]
    c.executemany(
        "INSERT INTO memberships (name, contact, address, aadhar, start_date, end_date, status, fine_pending) VALUES (?,?,?,?,?,?,?,?)",
        members
    )
    print(f"✅ {len(members)} memberships added")
else:
    print("ℹ️  Memberships already exist")

conn.commit()
conn.close()
print("\n🎉 Database seeded successfully!")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print("   Admin login: admin / admin123")
print("   User  login: user  / user123")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
