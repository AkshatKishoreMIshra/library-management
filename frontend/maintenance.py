import streamlit as st
import requests
import datetime

API_BASE_URL = "http://localhost:8000"

def show():
    st.title("🛠 Maintenance Module")
    
    tabs = st.tabs(["Add Book", "Update Book", "Add Membership", "Update Membership", "User Management"])
    
    with tabs[0]:
        st.subheader("➕ Add Book / Movie")
        with st.form("add_book_form"):
            b_type = st.radio("Type", ["Book", "Movie"], index=0)
            name = st.text_input("Name")
            author = st.text_input("Author")
            category = st.text_input("Category")
            cost = st.number_input("Cost", min_value=0.0)
            proc_date = st.date_input("Procurement Date", value=datetime.date.today())
            
            if st.form_submit_button("Confirm"):
                if not name or not author:
                    st.error("Please enter all details.")
                else:
                    payload = {
                        "name": name,
                        "author": author,
                        "category": category,
                        "cost": cost,
                        "procurement_date": str(proc_date),
                        "type": b_type
                    }
                    res = requests.post(f"{API_BASE_URL}/books/", json=payload)
                    if res.status_code == 200:
                        st.success("Item added successfully!")
                    else:
                        st.error("Failed to add item.")

    with tabs[1]:
        st.subheader("✏ Update Book / Movie")
        with st.form("update_book_search"):
            b_id = st.number_input("Serial No", min_value=1)
            if st.form_submit_button("Fetch Details"):
                # Simplified fetch from master list for demo
                res = requests.get(f"{API_BASE_URL}/books/")
                books = res.json()
                book = next((b for b in books if b['serial_no'] == b_id), None)
                if book:
                    st.session_state.edit_book = book
                    st.success("Details fetched!")
                else:
                    st.error("Book not found.")
        
        if 'edit_book' in st.session_state:
            eb = st.session_state.edit_book
            with st.form("update_book_details"):
                u_type = st.radio("Type", ["Book", "Movie"], index=0 if eb['type'] == "Book" else 1)
                u_name = st.text_input("Name", value=eb['name'])
                u_author = st.text_input("Author", value=eb['author'])
                u_cost = st.number_input("Cost", value=float(eb['cost']))
                if st.form_submit_button("Confirm Update"):
                    payload = {"name": u_name, "author": u_author, "cost": u_cost, "type": u_type, "procurement_date": eb['procurement_date']}
                    res = requests.put(f"{API_BASE_URL}/books/{b_id}", json=payload)
                    if res.status_code == 200:
                        st.success("Updated successfully!")
                        del st.session_state.edit_book
                    else:
                        st.error("Update failed.")

    with tabs[2]:
        st.subheader("➕ Add Membership")
        with st.form("add_membership_form"):
            m_name = st.text_input("Member Name")
            contact = st.text_input("Contact Number")
            address = st.text_input("Address")
            aadhar = st.text_input("Aadhar Card No")
            duration = st.radio("Duration", ["6 months", "1 year", "2 years"], index=0)
            
            if st.form_submit_button("Confirm"):
                if not all([m_name, contact, address, aadhar]):
                    st.error("All fields mandatory.")
                else:
                    payload = {
                        "name": m_name,
                        "contact": contact,
                        "address": address,
                        "aadhar": aadhar,
                        "duration": duration
                    }
                    res = requests.post(f"{API_BASE_URL}/memberships/", json=payload)
                    if res.status_code == 200:
                        st.success("Membership added!")
                    else:
                        st.error("Failed to add membership.")

    with tabs[3]:
        st.subheader("✏ Update Membership")
        m_id = st.number_input("Membership Number", min_value=1)
        if st.button("Fetch Member"):
            # Mock fetch
            st.info("Member details would appear here.")
        st.radio("Action", ["Extend (6 months)", "Cancel"])
        st.button("Confirm Action")

    with tabs[4]:
        st.subheader("👥 User Management")
        st.radio("User Type", ["New", "Existing"])
        st.text_input("Username")
        st.checkbox("Admin")
        st.button("Update User Status")
