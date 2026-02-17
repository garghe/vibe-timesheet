import streamlit as st
import utils
from datetime import date, timedelta
import pandas as pd

st.set_page_config(page_title="My Calendar", page_icon="📅")

if "token" not in st.session_state:
    st.warning("Please login first.")
    st.stop()

st.title("My Time Calendar")

# Sidebar for date selection or simply use a calendar widget
if "selected_date" not in st.session_state:
    st.session_state["selected_date"] = date.today()

def prev_day():
    st.session_state["selected_date"] -= timedelta(days=1)

def next_day():
    st.session_state["selected_date"] += timedelta(days=1)

col1, col2, col3 = st.columns([1, 2, 1])

with col1:
    st.button("⬅️ Previous Day", on_click=prev_day, use_container_width=True)

with col2:
    selected_date = st.date_input("Select Date", key="selected_date", label_visibility="collapsed")

with col3:
    st.button("Next Day ➡️", on_click=next_day, use_container_width=True)

# Fetch entries for the selected date (and maybe the whole week/month for query efficiency? but let's do day for now)
# We actually need to see what's logged.
# Let's show a weekly view or just the selected day's entries.

st.subheader(f"Entries for {selected_date}")

entries = utils.get_time_entries(st.session_state["token"], selected_date, selected_date)

if entries:
    df = pd.DataFrame(entries)
    # Map project_id to names? We need to fetch projects.
    projects = utils.get_projects(st.session_state["token"])
    project_map = {p['id']: p['title'] for p in projects}
    
    df['Project'] = df['project_id'].map(project_map)
    
    # st.dataframe(df[['Project', 'hours', 'description', 'status']])
    
    # Custom display to include actions
    
    # Check if we are editing an entry
    if "editing_entry" in st.session_state:
        entry_id = st.session_state["editing_entry"]
        # Find the entry data
        entry_data = next((e for e in entries if e['id'] == entry_id), None)
        
        if entry_data:
            st.markdown(f"### Edit Entry")
            with st.form("edit_entry"):
                # Get projects again for the dropdown
                projects = utils.get_projects(st.session_state["token"])
                project_options = {p['title']: p['id'] for p in projects if p['is_active']}
                
                # Find current project name
                current_project_name = next((k for k, v in project_options.items() if v == entry_data['project_id']), None)
                
                new_project_name = st.selectbox("Project", list(project_options.keys()), index=list(project_options.keys()).index(current_project_name) if current_project_name else 0)
                new_hours = st.number_input("Hours", min_value=1, max_value=24, value=entry_data['hours'])
                new_desc = st.text_area("Description", value=entry_data['description'] or "")
                
                col_save, col_cancel = st.columns(2)
                with col_save:
                    if st.form_submit_button("Save Changes"):
                        new_project_id = project_options[new_project_name]
                        res = utils.update_time_entry(st.session_state["token"], entry_id, new_project_id, new_hours, new_desc)
                        if res.status_code == 200:
                            st.success("Entry updated!")
                            del st.session_state["editing_entry"]
                            st.rerun()
                        else:
                            st.error(f"Error: {res.json().get('detail')}")
                with col_cancel:
                    if st.form_submit_button("Cancel"):
                        del st.session_state["editing_entry"]
                        st.rerun()
        else:
             # Entry might have been deleted or date changed
             del st.session_state["editing_entry"]
             st.rerun()

    for index, row in df.iterrows():
        col1, col2, col3, col4, col5 = st.columns([2, 1, 3, 1, 1])
        with col1:
            st.write(f"**{row['Project']}**")
        with col2:
            st.write(f"{row['hours']} hrs")
        with col3:
            st.write(row['description'])
        with col4:
            st.caption(row['status'])
        with col5:
            if row['status'] == 'submitted':
                if st.button("Recall", key=f"recall_{row['id']}"):
                    res = utils.recall_entry(st.session_state["token"], row['id'])
                    if res.status_code == 200:
                        st.success("Recalled!")
                        st.rerun()
                    else:
                        st.error(f"Error: {res.json().get('detail')}")
            elif row['status'] == 'draft':
                 if st.button("Edit", key=f"edit_{row['id']}"):
                     st.session_state["editing_entry"] = row['id']
                     st.rerun()

else:
    st.info("No entries for this date.")

# Add New Entry Form
st.markdown("### Log Time")
with st.form("log_time"):
    projects = utils.get_projects(st.session_state["token"])
    project_options = {p['title']: p['id'] for p in projects if p['is_active']}
    
    selected_project_name = st.selectbox("Project", list(project_options.keys()))
    hours = st.number_input("Hours", min_value=1, max_value=24, value=8)
    desc = st.text_area("Description")
    
    submitted = st.form_submit_button("Save Entry")
    
    if submitted:
        if not selected_project_name:
            st.error("Select a project")
        else:
            project_id = project_options[selected_project_name]
            res = utils.create_time_entry(st.session_state["token"], project_id, selected_date, hours, desc)
            if res.status_code == 200:
                st.success("Entry saved!")
                st.rerun()
            else:
                st.error(f"Error: {res.json().get('detail')}")

st.markdown("---")
st.markdown("### Submit Week")
st.caption("Once submitted, you cannot edit entries.")
if st.button("Submit entries for this week"):
    # Calculate start/end of week
    start_of_week = selected_date - timedelta(days=selected_date.weekday())
    end_of_week = start_of_week + timedelta(days=6)
    res = utils.submit_entries(st.session_state["token"], start_of_week, end_of_week)
    if res.status_code == 200:
        st.success("Week submitted successfully!")
        st.rerun()
    else:
        st.error("Failed to submit")
