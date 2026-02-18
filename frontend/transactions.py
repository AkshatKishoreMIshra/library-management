import streamlit as st
import requests
import datetime
import pandas as pd

API_BASE_URL = "http://localhost:8000"

def show():
    st.title("🔁 Transactions Module")
    
    task = st.sidebar.selectbox("Select Task", ["Search Book", "Issue Book", "Return Book"])
    
    if task == "Search Book":
        st.subheader("🔍 Search for Available Books")
        with st.form("search_form"):
            name = st.text_input("Book Name")
            author = st.text_input("Author Name")
            if st.form_submit_button("Search"):
                if not name and not author:
                    st.error("At least one filter must be selected.")
                else:
                    params = {"name": name, "author": author}
                    res = requests.get(f"{API_BASE_URL}/search-books/", params=params)
                    if res.status_code == 200:
                        books = res.json()
                        if not books:
                            st.warning("No books found.")
                        else:
                            df = pd.DataFrame(books)
                            st.write("Search Results:")
                            # Radio button logic for selection
                            selected_index = st.radio("Select a book to issue:", range(len(books)), format_func=lambda x: f"{books[x]['name']} by {books[x]['author']}")
                            if st.button("Select Book"):
                                st.session_state.selected_book = books[selected_index]
                                st.success(f"Selected: {books[selected_index]['name']}")
                    else:
                        st.error("Search failed.")

    elif task == "Return Book":
        st.subheader("🔄 Return Book")
        with st.form("return_search_form"):
            b_serial = st.number_input("Book Serial No", min_value=1)
            if st.form_submit_button("Search Issue"):
                # In a real app, this would fetch from backend
                # For now, let's assume we fetch the active issue
                res = requests.get(f"{API_BASE_URL}/reports/active-issues")
                issues = res.json()
                active_issue = next((i for i in issues if i['book_serial'] == b_serial), None)
                if active_issue:
                    st.session_state.active_return = active_issue
                    st.success("Issue found!")
                else:
                    st.error("No active issue found for this book.")

        if 'active_return' in st.session_state:
            issue = st.session_state.active_return
            with st.form("return_details_form"):
                st.text_input("Book Name", value=issue['book_name'], disabled=True)
                st.text_input("Author", value=issue['author'], disabled=True)
                st.write(f"Serial No: {issue['book_serial']}")
                st.write(f"Member: {issue['member_name']} (ID: {issue['membership_id']})")
                st.write(f"Issue Date: {issue['issue_date']}")
                ret_date = st.date_input("Return Date", value=datetime.date.today())
                if st.form_submit_button("Confirm Return"):
                    # Calculate fine (simplified: 10 per day)
                    due_date = datetime.datetime.strptime(issue['return_date'], '%Y-%m-%d').date()
                    fine = max(0, (ret_date - due_date).days * 10)
                    st.session_state.pending_fine = fine
                    st.session_state.return_payload = {
                        "book_serial": issue['book_serial'],
                        "actual_return_date": str(ret_date)
                    }
                    st.session_state.page_state = "PayFine" # Using a state flag
                    st.rerun()

    if st.session_state.get("page_state") == "PayFine":
        st.subheader("💰 Pay Fine")
        fine = st.session_state.pending_fine
        st.write(f"Calculated Fine: ₹{fine}")
        paid = False
        if fine > 0:
            paid = st.checkbox("Fine Paid")
        else:
            st.info("No fine applicable. You can confirm.")
            paid = True
            
        if st.button("Confirm Transaction"):
            if fine > 0 and not paid:
                st.error("Fine must be paid before returning the book.")
            else:
                payload = st.session_state.return_payload
                payload["fine_paid"] = paid
                res = requests.post(f"{API_BASE_URL}/return-book/", json=payload)
                if res.status_code == 200:
                    st.success("Book returned and transaction completed!")
                    del st.session_state.active_return
                    del st.session_state.page_state
                    st.button("Back to Transactions")
                else:
                    st.error("Transaction failed.")
