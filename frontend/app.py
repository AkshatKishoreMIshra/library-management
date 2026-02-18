import streamlit as st
import requests
import datetime
import importlib
import sys
import os

API = "http://localhost:8000"

st.set_page_config(
    page_title="Library Management System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Global CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.main { background: #f0f4f8; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1f36 0%, #2d3561 100%);
    color: white;
}
section[data-testid="stSidebar"] .stButton>button {
    background: rgba(255,255,255,0.1);
    color: white;
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 8px;
    width: 100%;
    margin-bottom: 4px;
    transition: all 0.2s;
}
section[data-testid="stSidebar"] .stButton>button:hover {
    background: rgba(255,255,255,0.25);
    border-color: rgba(255,255,255,0.5);
}

.metric-card {
    background: white;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    text-align: center;
    border-left: 4px solid #4f46e5;
    margin-bottom: 12px;
}
.metric-card h2 { font-size: 2rem; color: #4f46e5; margin: 0; }
.metric-card p  { color: #6b7280; margin: 4px 0 0 0; font-size: 0.9rem; }

.page-title {
    font-size: 1.8rem;
    font-weight: 700;
    color: #1a1f36;
    margin-bottom: 1.5rem;
    padding-bottom: 0.5rem;
    border-bottom: 3px solid #4f46e5;
}
.admin-banner {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 1.5rem;
}
.user-banner {
    background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    color: white;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 1.5rem;
}
.stButton>button { border-radius: 8px; font-weight: 500; transition: all 0.2s; }
.stDataFrame { border-radius: 8px; overflow: hidden; }
.role-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    background: #e0e7ff;
    color: #4f46e5;
}
.role-badge.admin { background: #fef3c7; color: #d97706; }
</style>
""", unsafe_allow_html=True)

# ── Session State Init ───────────────────────────────────────────────────────
for key, default in [
    ("user", None), ("role", None), ("page", "Login"),
    ("return_issue", None), ("fine_data", None), ("selected_book", None),
    ("search_results", None)
]:
    if key not in st.session_state:
        st.session_state[key] = default


def api_post(path, **kwargs):
    try:
        return requests.post(f"{API}{path}", **kwargs)
    except Exception as e:
        st.error(f"❌ Cannot connect to backend. Make sure the FastAPI server is running on port 8000.\nError: {e}")
        return None


def api_get(path, **kwargs):
    try:
        return requests.get(f"{API}{path}", **kwargs)
    except Exception as e:
        st.error(f"❌ Cannot connect to backend. Make sure the FastAPI server is running on port 8000.\nError: {e}")
        return None


def nav(page):
    st.session_state.page = page
    st.rerun()


def load_page_module(module_name):
    """Safely load a page module, reloading if already imported."""
    pages_dir = os.path.join(os.path.dirname(__file__), "pages")
    if pages_dir not in sys.path:
        sys.path.insert(0, os.path.dirname(__file__))
    full_name = f"pages.{module_name}"
    if full_name in sys.modules:
        return importlib.reload(sys.modules[full_name])
    return importlib.import_module(full_name)


# ── Login Page ───────────────────────────────────────────────────────────────
def login_page():
    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style='text-align:center; margin-bottom:2rem;'>
            <div style='font-size:4rem;'>📚</div>
            <h1 style='color:#1a1f36; font-size:1.8rem; font-weight:700; margin:0;'>Library Management System</h1>
            <p style='color:#6b7280; margin-top:6px;'>Sign in to your account</p>
        </div>
        """, unsafe_allow_html=True)

        tab_admin, tab_user = st.tabs(["🔐 Admin Login", "👤 User Login"])

        for tab, expected_role, label in [
            (tab_admin, "Admin", "admin"),
            (tab_user, "User", "user")
        ]:
            with tab:
                with st.form(f"login_{label}_form"):
                    username = st.text_input("Username", placeholder=f"Enter {label} username", key=f"uname_{label}")
                    password = st.text_input("Password", type="password", placeholder="Enter password", key=f"pwd_{label}")
                    submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")

                    if submitted:
                        if not username.strip() or not password.strip():
                            st.error("⚠️ Please enter both username and password.")
                        else:
                            res = api_post("/auth/login", data={"username": username.strip(), "password": password})
                            if res and res.status_code == 200:
                                data = res.json()
                                if data["role"] != expected_role:
                                    st.error(f"⛔ This login tab is for {expected_role}s only. Please use the correct tab.")
                                else:
                                    st.session_state.user = data["username"]
                                    st.session_state.role = data["role"]
                                    st.session_state.page = "Home"
                                    st.rerun()
                            elif res:
                                detail = res.json().get("detail", "Login failed. Check credentials.")
                                st.error(f"❌ {detail}")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style='text-align:center; background:#f8fafc; border-radius:8px; padding:12px; border:1px solid #e2e8f0;'>
            <small style='color:#6b7280;'>
                <b>Demo Credentials</b><br>
                Admin: <code>admin</code> / <code>admin123</code> &nbsp;|&nbsp;
                User: <code>user</code> / <code>user123</code>
            </small>
        </div>
        """, unsafe_allow_html=True)


# ── Sidebar ──────────────────────────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        badge_class = "admin" if st.session_state.role == "Admin" else ""
        st.markdown(f"""
        <div style='text-align:center; padding:1rem 0; border-bottom:1px solid rgba(255,255,255,0.2); margin-bottom:1rem;'>
            <div style='font-size:2.5rem;'>📚</div>
            <div style='color:white; font-weight:700; font-size:1rem;'>Library System</div>
            <div style='color:rgba(255,255,255,0.7); font-size:0.82rem; margin-top:6px;'>
                👤 <b>{st.session_state.user}</b>
            </div>
            <div style='margin-top:4px;'>
                <span class='role-badge {badge_class}'>{st.session_state.role}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<p style='color:rgba(255,255,255,0.45); font-size:0.72rem; text-transform:uppercase; letter-spacing:1px; margin:0.5rem 0 0.3rem 0;'>Navigation</p>", unsafe_allow_html=True)

        if st.button("🏠  Home", key="nav_home", use_container_width=True):
            nav("Home")

        # Maintenance ONLY for Admin
        if st.session_state.role == "Admin":
            if st.button("🛠  Maintenance", key="nav_maintenance", use_container_width=True):
                nav("Maintenance")

        if st.button("🔁  Transactions", key="nav_transactions", use_container_width=True):
            nav("Transactions")

        if st.button("📊  Reports", key="nav_reports", use_container_width=True):
            nav("Reports")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪  Logout", key="nav_logout", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()


# ── Admin Home Page ───────────────────────────────────────────────────────────
def admin_home():
    st.markdown("""
    <div class='admin-banner'>
        <h2 style='margin:0; font-size:1.5rem;'>🛡️ Admin Dashboard</h2>
        <p style='margin:4px 0 0 0; opacity:0.85;'>Full system access — Maintenance, Transactions, Reports & User Management</p>
    </div>
    """, unsafe_allow_html=True)

    books_res = api_get("/books/")
    members_res = api_get("/memberships/")
    issues_res = api_get("/reports/active-issues")
    overdue_res = api_get("/reports/overdue")

    books   = books_res.json()   if books_res   and books_res.status_code   == 200 else []
    members = members_res.json() if members_res and members_res.status_code == 200 else []
    issues  = issues_res.json()  if issues_res  and issues_res.status_code  == 200 else []
    overdue = overdue_res.json() if overdue_res and overdue_res.status_code == 200 else []

    available     = sum(1 for b in books if b["status"] == "Available")
    issued        = sum(1 for b in books if b["status"] == "Issued")
    active_members = sum(1 for m in members if m["status"] == "Active")

    c1, c2, c3, c4, c5 = st.columns(5)
    for col, val, label, color in [
        (c1, len(books),       "Total Items",     "#4f46e5"),
        (c2, available,        "Available",       "#10b981"),
        (c3, issued,           "Issued",          "#f59e0b"),
        (c4, active_members,   "Active Members",  "#3b82f6"),
        (c5, len(overdue),     "Overdue",         "#ef4444"),
    ]:
        with col:
            st.markdown(f"""
            <div class='metric-card' style='border-left-color:{color};'>
                <h2 style='color:{color};'>{val}</h2>
                <p>{label}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns([1, 2])

    with col_a:
        st.subheader("⚡ Quick Actions")
        if st.button("🛠 Go to Maintenance", use_container_width=True, type="primary"):
            nav("Maintenance")
        if st.button("🔍 Search & Issue Book", use_container_width=True):
            nav("Transactions")
        if st.button("🔄 Return a Book", use_container_width=True):
            nav("Transactions")
        if st.button("📊 View Reports", use_container_width=True):
            nav("Reports")

    with col_b:
        st.subheader("📌 Active Issues")
        if issues:
            import pandas as pd
            df = pd.DataFrame(issues)[["book_name", "member_name", "issue_date", "return_date"]]
            df.columns = ["Book", "Member", "Issue Date", "Due Date"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No active issues at the moment.")

        if overdue:
            st.subheader("⚠️ Overdue Books")
            import pandas as pd
            df2 = pd.DataFrame(overdue)[["book_name", "member_name", "due_date", "days_overdue", "estimated_fine"]]
            df2.columns = ["Book", "Member", "Due Date", "Days Late", "Est. Fine (₹)"]
            st.dataframe(df2, use_container_width=True, hide_index=True)


# ── User Home Page ────────────────────────────────────────────────────────────
def user_home():
    st.markdown(f"""
    <div class='user-banner'>
        <h2 style='margin:0; font-size:1.5rem;'>👤 Welcome, {st.session_state.user}!</h2>
        <p style='margin:4px 0 0 0; opacity:0.85;'>You have access to Transactions and Reports</p>
    </div>
    """, unsafe_allow_html=True)

    books_res  = api_get("/books/")
    issues_res = api_get("/reports/active-issues")

    books  = books_res.json()  if books_res  and books_res.status_code  == 200 else []
    issues = issues_res.json() if issues_res and issues_res.status_code == 200 else []

    available = sum(1 for b in books if b["status"] == "Available")
    issued    = sum(1 for b in books if b["status"] == "Issued")

    c1, c2, c3 = st.columns(3)
    for col, val, label, color in [
        (c1, len(books),  "Total Items",  "#4f46e5"),
        (c2, available,   "Available",    "#10b981"),
        (c3, issued,      "Currently Issued", "#f59e0b"),
    ]:
        with col:
            st.markdown(f"""
            <div class='metric-card' style='border-left-color:{color};'>
                <h2 style='color:{color};'>{val}</h2>
                <p>{label}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns([1, 2])

    with col_a:
        st.subheader("⚡ Quick Actions")
        if st.button("🔍 Search & Issue Book", use_container_width=True, type="primary"):
            nav("Transactions")
        if st.button("🔄 Return a Book", use_container_width=True):
            nav("Transactions")
        if st.button("📊 View Reports", use_container_width=True):
            nav("Reports")

    with col_b:
        st.subheader("📌 Active Issues")
        if issues:
            import pandas as pd
            df = pd.DataFrame(issues)[["book_name", "member_name", "issue_date", "return_date"]]
            df.columns = ["Book", "Member", "Issue Date", "Due Date"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No active issues at the moment.")


# ── Main Router ───────────────────────────────────────────────────────────────
if not st.session_state.user:
    login_page()
else:
    sidebar()
    page = st.session_state.page

    if page == "Home":
        if st.session_state.role == "Admin":
            admin_home()
        else:
            user_home()

    elif page == "Maintenance":
        if st.session_state.role != "Admin":
            st.error("⛔ Access Denied. This page is for Admins only.")
            st.stop()
        mod = load_page_module("maintenance")
        mod.show()

    elif page == "Transactions":
        mod = load_page_module("transactions")
        mod.show()

    elif page == "Reports":
        mod = load_page_module("reports")
        mod.show()
