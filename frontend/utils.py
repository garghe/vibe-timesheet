import requests
import streamlit as st
import os
from datetime import datetime

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

def login_google(google_token):
    try:
        response = requests.post(f"{BACKEND_URL}/auth/login", data={"password": google_token, "username": "unused"})
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Connection error: {e}")
        return None

def get_current_user(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BACKEND_URL}/users/me", headers=headers)
    if response.status_code == 200:
        return response.json()
    return None

def get_projects(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BACKEND_URL}/projects/", headers=headers)
    if response.status_code == 200:
        return response.json()
    return []

def create_project(token, title, description):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BACKEND_URL}/projects/", 
        json={"title": title, "description": description}, 
        headers=headers
    )
    return response

def get_users(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BACKEND_URL}/users/", headers=headers)
    if response.status_code == 200:
        return response.json()
    return []

def create_user(token, email, is_admin, max_working_hours):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BACKEND_URL}/users/", 
        json={"email": email, "is_admin": is_admin, "max_working_hours": max_working_hours}, 
        headers=headers
    )
    return response

def get_time_entries(token, start_date, end_date):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BACKEND_URL}/time-entries/", 
        params={"start_date": start_date, "end_date": end_date},
        headers=headers
    )
    if response.status_code == 200:
        return response.json()
    return []

def create_time_entry(token, project_id, date, hours, description):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BACKEND_URL}/time-entries/",
        json={
            "project_id": project_id,
            "date": str(date),
            "hours": hours,
            "description": description
        },
        headers=headers
    )
    return response

def submit_entries(token, start_date, end_date):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BACKEND_URL}/time-entries/submit",
        params={"start_date": start_date, "end_date": end_date},
        headers=headers
    )
    return response

def unlock_entry(token, entry_id):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BACKEND_URL}/time-entries/{entry_id}/unlock", headers=headers)
    return response

def recall_entry(token, entry_id):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BACKEND_URL}/time-entries/{entry_id}/recall", headers=headers)
    return response

def update_time_entry(token, entry_id, project_id=None, hours=None, description=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = {}
    if project_id:
        data["project_id"] = project_id
    if hours:
        data["hours"] = hours
    if description is not None:
        data["description"] = description
        
    response = requests.put(
        f"{BACKEND_URL}/time-entries/{entry_id}",
        json=data,
        headers=headers
    )
    return response

def get_report_url(token, start_date, end_date):
    # This just constructs the URL for the button, or we can download it via requests
    return f"{BACKEND_URL}/reports/export?start_date={start_date}&end_date={end_date}"
