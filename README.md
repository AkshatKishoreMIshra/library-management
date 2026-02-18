# Library Management System

A **production-grade, role-based Library Management System** built with FastAPI, Streamlit, and SQLite.

## 🚀 Quick Start (One Command)

```bash
start.bat
```

This will:
1. Create virtual environment (if not exists)
2. Install all dependencies
3. Seed the database with sample data
4. Start the FastAPI backend on port 8000
5. Start the Streamlit frontend on port 8501

## 🔑 Default Credentials

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | `admin`  | `admin123`|
| User  | `user`   | `user123` |

## 📁 Project Structure

```
library-management/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── models.py            # SQLAlchemy ORM models
│   ├── database.py          # DB engine & session
│   ├── auth.py              # Password hashing (bcrypt)
│   ├── db_init.py           # Database seeder
│   └── routers/
│       ├── auth.py          # Login endpoint
│       ├── books.py         # Book CRUD + search
│       ├── memberships.py   # Membership CRUD
│       ├── transactions.py  # Issue / Return / Fine
│       ├── reports.py       # All 6 report endpoints
│       └── users.py         # User management
├── frontend/
│   ├── app.py               # Streamlit main app
│   └── pages/
│       ├── maintenance.py   # Admin maintenance module
│       ├── transactions.py  # Issue/Return/Fine UI
│       └── reports.py       # Reports dashboard
├── data/
│   └── library.db           # SQLite database
├── requirements.txt
├── start.bat                # One-click startup
└── README.md
```

## 🏗 Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed database
python -m backend.db_init

# 4. Start backend (Terminal 1)
uvicorn backend.main:app --reload

# 5. Start frontend (Terminal 2)
streamlit run frontend/app.py
```

## 🔗 URLs

- **Frontend**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

## 🏛 Modules

| Module | Admin | User |
|--------|-------|------|
| Maintenance (Books, Members, Users) | ✅ | ❌ |
| Transactions (Search, Issue, Return, Fine) | ✅ | ✅ |
| Reports (6 reports) | ✅ | ✅ |

## 💰 Fine Calculation

- **Rate**: ₹50 per day overdue
- Fine is calculated automatically on return
- Book cannot be returned until fine is paid
