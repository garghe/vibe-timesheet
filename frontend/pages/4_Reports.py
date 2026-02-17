import streamlit as st
import utils
import pandas as pd
from datetime import date, timedelta
import requests

st.set_page_config(page_title="Reports", page_icon="📊")

if "token" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

if not st.session_state["user"].get("is_admin"):
    st.error("Access Denied. Admin only.")
    st.stop()

st.title("Reports Export")

col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input("Start Date", date.today() - timedelta(days=30))
with col2:
    end_date = st.date_input("End Date", date.today())

if st.button("Generate Excel Report"):
    url = utils.get_report_url(st.session_state["token"], start_date, end_date)
    headers = {"Authorization": f"Bearer {st.session_state['token']}"}
    
    # We need to download it in python to serve it as a file download button in streamlit
    try:
        # Construct the params manually since get_report_url returned a string url
        # actually utils.get_report_url returns the full url with params
        # But we need to make the request with headers
        # Re-construct for requests
        import os
        BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
        
        res = requests.get(
            f"{BACKEND_URL}/reports/export",
            params={"start_date": start_date, "end_date": end_date},
            headers=headers
        )
        
        if res.status_code == 200:
            st.download_button(
                label="Download Excel",
                data=res.content,
                file_name=f"report_{start_date}_{end_date}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.error(f"Failed to generate report: {res.status_code}")
    except Exception as e:
        st.error(f"Error: {e}")
