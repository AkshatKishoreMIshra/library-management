import streamlit as st
import requests
import datetime

API = "http://localhost:8000"


def api_get(path, **kw):
    try:
        return requests.get(f"{API}{path}", **kw)
    except Exception as e:
        st.error(f"API Error: {e}")
        return None


def api_post(path, **kw):
    try:
        return requests.post(f"{API}{path}", **kw)
    except Exception as e:
        st.error(f"API Error: {e}")
        return None


def api_put(path, **kw):
    try:
        return requests.put(f"{API}{path}", **kw)
    except Exception as e:
        st.error(f"API Error: {e}")
        return None


def show():
    st.markdown("<div class='page-title'>🛠 Maintenance Module</div>", unsafe_allow_html=True)
    st.caption("Admin-only: Manage books, movies, memberships, and users.")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "➕ Add Book/Movie",
        "✏️ Update Book/Movie",
        "👥 Add Membership",
        "🔄 Update Membership",
        "👤 User Management"
    ])

    # ── TAB 1: Add Book ──────────────────────────────────────────────────────
    with tab1:
        st.subheader("Add New Book or Movie")
        with st.form("add_book_form", clear_on_submit=True):
            b_type = st.radio("Type", ["Book", "Movie"], horizontal=True)
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Title *")
                author = st.text_input("Author / Director *")
                category = st.text_input("Category *")
            with col2:
                cost = st.number_input("Cost (₹) *", min_value=0.0, step=10.0)
                proc_date = st.date_input("Procurement Date *", value=datetime.date.today())

            submitted = st.form_submit_button("✅ Add Item", type="primary", use_container_width=True)
            if submitted:
                errors = []
                if not name.strip():   errors.append("Title is required.")
                if not author.strip(): errors.append("Author/Director is required.")
                if not category.strip(): errors.append("Category is required.")
                if errors:
                    for e in errors:
                        st.error(e)
                else:
                    payload = {"name": name, "author": author, "category": category,
                               "type": b_type, "cost": cost, "procurement_date": str(proc_date)}
                    res = api_post("/books/", json=payload)
                    if res and res.status_code == 200:
                        st.success(f"✅ {b_type} '{name}' added successfully!")
                    elif res:
                        st.error(res.json().get("detail", "Failed to add item."))

    # ── TAB 2: Update Book ───────────────────────────────────────────────────
    with tab2:
        st.subheader("Update Existing Book or Movie")
        serial_input = st.number_input("Enter Serial No to fetch details", min_value=1, step=1, key="upd_serial")
        if st.button("🔍 Fetch Details", key="fetch_book"):
            res = api_get(f"/books/{serial_input}")
            if res and res.status_code == 200:
                st.session_state.edit_book = res.json()
                st.success("Details loaded.")
            else:
                st.error("Book not found.")

        if st.session_state.get("edit_book"):
            eb = st.session_state.edit_book
            with st.form("update_book_form"):
                u_type = st.radio("Type", ["Book", "Movie"], index=0 if eb["type"] == "Book" else 1, horizontal=True)
                col1, col2 = st.columns(2)
                with col1:
                    u_name = st.text_input("Title *", value=eb["name"])
                    u_author = st.text_input("Author / Director *", value=eb["author"])
                    u_cat = st.text_input("Category *", value=eb.get("category", ""))
                with col2:
                    u_cost = st.number_input("Cost (₹) *", value=float(eb["cost"]), step=10.0)
                    u_date = st.date_input("Procurement Date *",
                                           value=datetime.date.fromisoformat(eb["procurement_date"]) if eb.get("procurement_date") else datetime.date.today())

                if st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True):
                    errors = []
                    if not u_name.strip():   errors.append("Title is required.")
                    if not u_author.strip(): errors.append("Author is required.")
                    if not u_cat.strip():    errors.append("Category is required.")
                    if errors:
                        for e in errors: st.error(e)
                    else:
                        payload = {"name": u_name, "author": u_author, "category": u_cat,
                                   "type": u_type, "cost": u_cost, "procurement_date": str(u_date)}
                        res = api_put(f"/books/{serial_input}", json=payload)
                        if res and res.status_code == 200:
                            st.success("✅ Book updated successfully!")
                            del st.session_state.edit_book
                        elif res:
                            st.error(res.json().get("detail", "Update failed."))

    # ── TAB 3: Add Membership ────────────────────────────────────────────────
    with tab3:
        st.subheader("Add New Membership")
        with st.form("add_membership_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                m_name = st.text_input("Full Name *")
                m_contact = st.text_input("Contact Number *")
                m_address = st.text_area("Address *", height=80)
            with col2:
                m_aadhar = st.text_input("Aadhar Number *")
                duration = st.radio("Membership Duration *", ["6 months", "1 year", "2 years"], index=0)

            if st.form_submit_button("✅ Create Membership", type="primary", use_container_width=True):
                errors = []
                if not m_name.strip():    errors.append("Name is required.")
                if not m_contact.strip(): errors.append("Contact is required.")
                if not m_address.strip(): errors.append("Address is required.")
                if not m_aadhar.strip():  errors.append("Aadhar is required.")
                if errors:
                    for e in errors: st.error(e)
                else:
                    payload = {"name": m_name, "contact": m_contact,
                               "address": m_address, "aadhar": m_aadhar, "duration": duration}
                    res = api_post("/memberships/", json=payload)
                    if res and res.status_code == 200:
                        data = res.json()
                        st.success(f"✅ Membership #{data['membership_id']} created for {data['name']}!")
                    elif res:
                        st.error(res.json().get("detail", "Failed."))

    # ── TAB 4: Update Membership ─────────────────────────────────────────────
    with tab4:
        st.subheader("Update Membership")
        m_id_input = st.number_input("Membership Number *", min_value=1, step=1, key="upd_mem_id")
        if st.button("🔍 Fetch Member", key="fetch_member"):
            res = api_get(f"/memberships/{m_id_input}")
            if res and res.status_code == 200:
                st.session_state.edit_member = res.json()
                st.success("Member details loaded.")
            else:
                st.error("Membership not found.")

        if st.session_state.get("edit_member"):
            em = st.session_state.edit_member
            st.info(f"**{em['name']}** | Contact: {em['contact']} | Status: {em['status']} | Expires: {em['end_date']}")
            with st.form("update_membership_form"):
                action = st.radio("Action", ["Extend Membership", "Cancel Membership"], index=0)
                ext_duration = st.radio("Extension Duration", ["6 months", "1 year", "2 years"], index=0,
                                        disabled=(action == "Cancel Membership"))
                if st.form_submit_button("✅ Confirm", type="primary", use_container_width=True):
                    act = "cancel" if action == "Cancel Membership" else "extend"
                    payload = {"action": act, "duration": ext_duration}
                    res = api_put(f"/memberships/{m_id_input}", json=payload)
                    if res and res.status_code == 200:
                        st.success(f"✅ Membership {'cancelled' if act == 'cancel' else 'extended'} successfully!")
                        del st.session_state.edit_member
                    elif res:
                        st.error(res.json().get("detail", "Failed."))

    # ── TAB 5: User Management ───────────────────────────────────────────────
    with tab5:
        st.subheader("User Management")
        user_type = st.radio("Select", ["New User", "Existing User"], horizontal=True, key="user_mgmt_type")

        if user_type == "New User":
            with st.form("add_user_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                with col1:
                    new_uname = st.text_input("Username *")
                    new_pwd = st.text_input("Password *", type="password")
                with col2:
                    is_admin = st.checkbox("Admin Role")
                    is_active = st.checkbox("Active", value=True)

                if st.form_submit_button("✅ Create User", type="primary", use_container_width=True):
                    if not new_uname.strip() or not new_pwd.strip():
                        st.error("Username and password are required.")
                    else:
                        payload = {"username": new_uname, "password": new_pwd,
                                   "role": "Admin" if is_admin else "User", "is_active": is_active}
                        res = api_post("/users/", json=payload)
                        if res and res.status_code == 200:
                            st.success(f"✅ User '{new_uname}' created!")
                        elif res:
                            st.error(res.json().get("detail", "Failed."))

        else:  # Existing user
            users_res = api_get("/users/")
            if users_res and users_res.status_code == 200:
                users = users_res.json()
                usernames = [u["username"] for u in users]
                sel_user = st.selectbox("Select User", usernames)
                sel_data = next((u for u in users if u["username"] == sel_user), None)
                if sel_data:
                    with st.form("update_user_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            new_role = st.selectbox("Role", ["User", "Admin"],
                                                    index=0 if sel_data["role"] == "User" else 1)
                        with col2:
                            new_active = st.checkbox("Active", value=sel_data["is_active"])
                        new_pwd2 = st.text_input("New Password (leave blank to keep)", type="password")

                        if st.form_submit_button("💾 Update User", type="primary", use_container_width=True):
                            payload = {"role": new_role, "is_active": new_active}
                            if new_pwd2.strip():
                                payload["password"] = new_pwd2
                            res = api_put(f"/users/{sel_user}", json=payload)
                            if res and res.status_code == 200:
                                st.success(f"✅ User '{sel_user}' updated!")
                            elif res:
                                st.error(res.json().get("detail", "Failed."))
