import streamlit as st
import requests
import pandas as pd

API_BASE_URL = "http://localhost:8000"

def show():
    st.title("📊 Reports Module")
    
    report_type = st.selectbox("Select Report", ["Master List of Books", "Active Issues"])
    
    if report_type == "Master List of Books":
        res = requests.get(f"{API_BASE_URL}/books/")
        if res.status_code == 200:
            st.dataframe(pd.DataFrame(res.json()))
            
    elif report_type == "Active Issues":
        res = requests.get(f"{API_BASE_URL}/reports/active-issues")
        if res.status_code == 200:
            st.dataframe(pd.DataFrame(res.json()))
