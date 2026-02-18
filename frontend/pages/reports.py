import streamlit as st
import requests
import pandas as pd

API = "http://localhost:8000"


def api_get(path, **kw):
    try:
        return requests.get(f"{API}{path}", **kw)
    except Exception as e:
        st.error(f"API Error: {e}")
        return None


def show_table(data, title, empty_msg="No data available."):
    st.subheader(title)
    if not data:
        st.info(empty_msg)
        return
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.caption(f"Total records: {len(df)}")


def show():
    st.markdown("<div class='page-title'>📊 Reports Module</div>", unsafe_allow_html=True)
    st.caption("Read-only reports. All data is live from the database.")

    report = st.selectbox("Select Report", [
        "📚 Master List of Books",
        "🎬 Master List of Movies",
        "👥 Master List of Memberships",
        "📋 Active Issues",
        "⚠️ Overdue Returns",
        "📜 All Issue History",
    ])

    st.markdown("---")

    if report == "📚 Master List of Books":
        res = api_get("/reports/books")
        data = res.json() if res and res.status_code == 200 else []
        show_table(data, "📚 Master List of Books")

    elif report == "🎬 Master List of Movies":
        res = api_get("/reports/movies")
        data = res.json() if res and res.status_code == 200 else []
        show_table(data, "🎬 Master List of Movies")

    elif report == "👥 Master List of Memberships":
        res = api_get("/reports/memberships")
        data = res.json() if res and res.status_code == 200 else []
        show_table(data, "👥 Master List of Memberships")

    elif report == "📋 Active Issues":
        res = api_get("/reports/active-issues")
        data = res.json() if res and res.status_code == 200 else []
        # Metrics
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Active Issues", len(data))
        show_table(data, "📋 Currently Issued Books")

    elif report == "⚠️ Overdue Returns":
        res = api_get("/reports/overdue")
        data = res.json() if res and res.status_code == 200 else []
        if data:
            total_fine = sum(d.get("estimated_fine", 0) for d in data)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Overdue Books", len(data))
            with col2:
                st.metric("Total Estimated Fine", f"₹{total_fine:,.0f}")
        show_table(data, "⚠️ Overdue Returns", "No overdue returns. 🎉")

    elif report == "📜 All Issue History":
        res = api_get("/reports/all-issues")
        data = res.json() if res and res.status_code == 200 else []
        show_table(data, "📜 Complete Issue History")
