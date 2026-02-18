import streamlit as st
import requests
import datetime
import pandas as pd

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


def show():
    st.markdown("<div class='page-title'>🔁 Transactions Module</div>", unsafe_allow_html=True)

    # Sub-page state
    if "tx_tab" not in st.session_state:
        st.session_state.tx_tab = "Search Book"

    tab1, tab2, tab3 = st.tabs(["🔍 Search & Book Available", "📖 Issue Book", "🔄 Return Book"])

    # ── TAB 1: Search Book ───────────────────────────────────────────────────
    with tab1:
        st.subheader("Search Available Books / Movies")
        st.caption("Fill at least one field to search.")

        with st.form("search_form"):
            col1, col2, col3 = st.columns(3)
            with col1:
                s_name = st.text_input("Book / Movie Title")
            with col2:
                s_author = st.text_input("Author / Director")
            with col3:
                s_cat = st.text_input("Category")

            searched = st.form_submit_button("🔍 Search", type="primary", use_container_width=True)

        if searched:
            if not s_name.strip() and not s_author.strip() and not s_cat.strip():
                st.error("⚠️ Please fill at least one search field before submitting.")
            else:
                params = {}
                if s_name.strip():   params["name"] = s_name
                if s_author.strip(): params["author"] = s_author
                if s_cat.strip():    params["category"] = s_cat
                res = api_get("/books/available", params=params)
                if res and res.status_code == 200:
                    books = res.json()
                    if not books:
                        st.warning("No available books found matching your search.")
                    else:
                        st.success(f"Found {len(books)} available item(s).")
                        st.session_state.search_results = books

        if st.session_state.get("search_results"):
            books = st.session_state.search_results
            st.markdown("#### Search Results")
            st.caption("Select a book using the radio button, then go to 'Issue Book' tab.")

            # Build display dataframe
            df_data = []
            for b in books:
                df_data.append({
                    "Serial No": b["serial_no"],
                    "Title": b["name"],
                    "Author": b["author"],
                    "Category": b.get("category", ""),
                    "Type": b["type"],
                    "Cost (₹)": b["cost"],
                })
            df = pd.DataFrame(df_data)

            # Radio button selection
            options = [f"#{b['serial_no']} - {b['name']} by {b['author']}" for b in books]
            selected_idx = st.radio("Select a book to issue:", range(len(options)),
                                    format_func=lambda i: options[i])
            st.dataframe(df, use_container_width=True, hide_index=True)

            if st.button("✅ Select This Book for Issue", type="primary"):
                st.session_state.selected_book = books[selected_idx]
                st.success(f"Selected: **{books[selected_idx]['name']}** — Go to 'Issue Book' tab.")

    # ── TAB 2: Issue Book ────────────────────────────────────────────────────
    with tab2:
        st.subheader("Issue Book to Member")

        if not st.session_state.get("selected_book"):
            st.info("ℹ️ Please search and select a book from the 'Search & Book Available' tab first.")
        else:
            book = st.session_state.selected_book
            st.markdown(f"""
            <div style='background:#e0e7ff; border-radius:8px; padding:12px; margin-bottom:1rem;'>
                <b>📖 Selected:</b> {book['name']} &nbsp;|&nbsp;
                <b>Author:</b> {book['author']} &nbsp;|&nbsp;
                <b>Serial No:</b> {book['serial_no']}
            </div>
            """, unsafe_allow_html=True)

            with st.form("issue_form"):
                col1, col2 = st.columns(2)
                with col1:
                    st.text_input("Book Title", value=book["name"], disabled=True)
                    st.text_input("Author", value=book["author"], disabled=True)
                    membership_id = st.number_input("Membership ID *", min_value=1, step=1)
                with col2:
                    today = datetime.date.today()
                    issue_date = st.date_input("Issue Date *", value=today, min_value=today)
                    max_return = issue_date + datetime.timedelta(days=15)
                    return_date = st.date_input("Return Date *", value=max_return,
                                                min_value=issue_date,
                                                max_value=max_return)
                    remarks = st.text_area("Remarks (Optional)", height=80)

                if st.form_submit_button("📖 Issue Book", type="primary", use_container_width=True):
                    errors = []
                    if issue_date < today:
                        errors.append("Issue date cannot be earlier than today.")
                    if return_date > issue_date + datetime.timedelta(days=15):
                        errors.append("Return date cannot exceed 15 days from issue date.")
                    if membership_id < 1:
                        errors.append("Valid Membership ID is required.")

                    if errors:
                        for e in errors: st.error(e)
                    else:
                        payload = {
                            "book_serial": book["serial_no"],
                            "membership_id": int(membership_id),
                            "issue_date": str(issue_date),
                            "return_date": str(return_date),
                            "remarks": remarks or None
                        }
                        res = api_post("/transactions/issue", json=payload)
                        if res and res.status_code == 200:
                            st.success(f"✅ Book issued successfully! Issue ID: {res.json()['issue_id']}")
                            del st.session_state.selected_book
                            if "search_results" in st.session_state:
                                del st.session_state.search_results
                        elif res:
                            st.error(res.json().get("detail", "Issue failed."))

    # ── TAB 3: Return Book ───────────────────────────────────────────────────
    with tab3:
        st.subheader("Return Book")

        # Step 1: Find active issue
        if not st.session_state.get("return_issue"):
            with st.form("return_search_form"):
                r_serial = st.number_input("Book Serial No *", min_value=1, step=1)
                if st.form_submit_button("🔍 Find Active Issue", type="primary", use_container_width=True):
                    if r_serial < 1:
                        st.error("Please enter a valid serial number.")
                    else:
                        res = api_get(f"/transactions/active-issue/{int(r_serial)}")
                        if res and res.status_code == 200:
                            st.session_state.return_issue = res.json()
                            st.rerun()
                        elif res:
                            st.error(res.json().get("detail", "No active issue found."))

        # Step 2: Show details and confirm return
        if st.session_state.get("return_issue") and not st.session_state.get("fine_data"):
            issue = st.session_state.return_issue
            st.markdown(f"""
            <div style='background:#fef3c7; border-radius:8px; padding:12px; margin-bottom:1rem;'>
                <b>📖 Book:</b> {issue['book_name']} &nbsp;|&nbsp;
                <b>Author:</b> {issue['author']} &nbsp;|&nbsp;
                <b>Serial:</b> {issue['book_serial']}<br>
                <b>Member:</b> {issue['member_name']} (ID: {issue['membership_id']}) &nbsp;|&nbsp;
                <b>Issued:</b> {issue['issue_date']} &nbsp;|&nbsp;
                <b>Due:</b> {issue['return_date']}
            </div>
            """, unsafe_allow_html=True)

            with st.form("return_confirm_form"):
                st.text_input("Book Name", value=issue["book_name"], disabled=True)
                st.text_input("Author", value=issue["author"], disabled=True)
                st.text_input("Serial No", value=str(issue["book_serial"]), disabled=True)
                st.text_input("Issue Date", value=str(issue["issue_date"]), disabled=True)

                due_date = datetime.date.fromisoformat(issue["return_date"])
                actual_return = st.date_input("Actual Return Date *", value=datetime.date.today())
                ret_remarks = st.text_area("Remarks (Optional)", height=60)

                if st.form_submit_button("➡️ Proceed to Pay Fine", type="primary", use_container_width=True):
                    days_late = max(0, (actual_return - due_date).days)
                    fine = days_late * 50
                    st.session_state.fine_data = {
                        "book_serial": issue["book_serial"],
                        "book_name": issue["book_name"],
                        "member_name": issue["member_name"],
                        "due_date": str(due_date),
                        "actual_return_date": str(actual_return),
                        "days_late": days_late,
                        "fine_calculated": fine,
                        "remarks": ret_remarks
                    }
                    st.rerun()

            if st.button("❌ Cancel", key="cancel_return"):
                st.session_state.return_issue = None
                st.rerun()

        # Step 3: Pay Fine page
        if st.session_state.get("fine_data"):
            fd = st.session_state.fine_data
            st.markdown("---")
            st.subheader("💰 Pay Fine")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"""
                | Field | Value |
                |---|---|
                | Book | {fd['book_name']} |
                | Member | {fd['member_name']} |
                | Due Date | {fd['due_date']} |
                | Return Date | {fd['actual_return_date']} |
                | Days Late | {fd['days_late']} |
                """)
            with col2:
                fine_color = "#ef4444" if fd["fine_calculated"] > 0 else "#10b981"
                st.markdown(f"""
                <div style='background:{fine_color}22; border:2px solid {fine_color};
                            border-radius:12px; padding:20px; text-align:center;'>
                    <div style='font-size:0.9rem; color:{fine_color}; font-weight:600;'>CALCULATED FINE</div>
                    <div style='font-size:2.5rem; font-weight:700; color:{fine_color};'>
                        ₹{fd['fine_calculated']:.0f}
                    </div>
                    <div style='font-size:0.8rem; color:#6b7280;'>₹50 per day × {fd['days_late']} days</div>
                </div>
                """, unsafe_allow_html=True)

            fine_paid = False
            if fd["fine_calculated"] > 0:
                fine_paid = st.checkbox("✅ Fine Paid (mandatory to proceed)")
                if not fine_paid:
                    st.warning("⚠️ You must confirm fine payment before completing the return.")
            else:
                st.success("✅ No fine applicable. You can confirm the return directly.")
                fine_paid = True

            col_confirm, col_cancel = st.columns(2)
            with col_confirm:
                if st.button("✅ Confirm Return", type="primary", use_container_width=True):
                    if fd["fine_calculated"] > 0 and not fine_paid:
                        st.error("Fine must be paid before returning the book.")
                    else:
                        payload = {
                            "book_serial": fd["book_serial"],
                            "actual_return_date": fd["actual_return_date"],
                            "fine_paid": fine_paid,
                            "remarks": fd.get("remarks")
                        }
                        res = api_post("/transactions/return", json=payload)
                        if res and res.status_code == 200:
                            st.success("🎉 Book returned successfully! Transaction complete.")
                            st.session_state.return_issue = None
                            st.session_state.fine_data = None
                        elif res:
                            st.error(res.json().get("detail", "Return failed."))
            with col_cancel:
                if st.button("❌ Cancel", use_container_width=True, key="cancel_fine"):
                    st.session_state.return_issue = None
                    st.session_state.fine_data = None
                    st.rerun()
