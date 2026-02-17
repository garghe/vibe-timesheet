import streamlit as st
import utils

st.set_page_config(page_title="Admin Dashboard", page_icon="🛠️")

if "token" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

if not st.session_state["user"].get("is_admin"):
    st.error("Access Denied. Admin only.")
    st.stop()

st.title("Admin Dashboard")

tab1, tab2 = st.tabs(["User Management", "Project Management"])

with tab1:
    st.header("Users")
    
    # Create User
    with st.expander("Create New User"):
        with st.form("create_user"):
            new_email = st.text_input("Email")
            is_admin = st.checkbox("Is Admin?")
            max_hours = st.number_input("Max Working Hours", value=8)
            submit_user = st.form_submit_button("Create User")
            
            if submit_user:
                res = utils.create_user(st.session_state["token"], new_email, is_admin, max_hours)
                if res.status_code == 200:
                    st.success("User created!")
                    st.rerun()
                else:
                    st.error(f"Error: {res.json().get('detail')}")

    # List Users
    users = utils.get_users(st.session_state["token"])
    st.dataframe(users)

with tab2:
    st.header("Projects")
    
    # Create Project
    with st.expander("Create New Project"):
        with st.form("create_project"):
            title = st.text_input("Project Title")
            desc = st.text_area("Description")
            submit_proj = st.form_submit_button("Create Project")
            
            if submit_proj:
                res = utils.create_project(st.session_state["token"], title, desc)
                if res.status_code == 200:
                    st.success("Project created!")
                    st.rerun()
                else:
                    st.error(f"Error: {res.json().get('detail')}")

    # List Projects
    projects = utils.get_projects(st.session_state["token"])
    st.dataframe(projects)
