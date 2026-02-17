import streamlit as st
import utils
import os

st.set_page_config(page_title="Time Tracker Login", page_icon="🔒")

st.title("Time Tracker Login")

# Check if already logged in
if "token" in st.session_state:
    st.success(f"Logged in as {st.session_state.user['email']}")
    if st.button("Logout"):
        del st.session_state["token"]
        del st.session_state["user"]
        st.rerun()
else:
    # For this POC, we will use a "Dev Login" if no Google Client ID is configured,
    # or simulate the flow. Real Google SSO in Streamlit often requires external components or redirects.
    # We'll provide a simple input for "Google ID Token" to simulate the flow or allow Dev login.
    
    # Check query params for token (handling redirect from backend)
    query_params = st.query_params if hasattr(st, "query_params") else st.experimental_get_query_params()
    
    # Helper to get param value whether it's list or string
    def get_param(params, key):
        if key not in params: return None
        val = params[key]
        return val[0] if isinstance(val, list) else val

    token = get_param(query_params, "token")
    error = get_param(query_params, "error")

    if token:
        st.session_state["token"] = token
        # Clean query params by rerunning without them? 
        # Streamlit manual param cleaning is tricky, but let's just proceed.
        # Ideally we redirect to base url, but st.rerun() with cleared params is better.
        # For now, just setting session state.
        user = utils.get_current_user(token)
        if user:
            st.session_state["user"] = user
            st.success("Logged in successfully!")
            st.rerun()
        else:
            st.error("Invalid token received.")

    if error:
        st.error(f"Login failed: {error}")

    st.markdown("### Login")
    
    # Use the backend URL for redirect
    # We assume 'localhost:8080' is mapped to backend for the browser
    # But usually backend is internal. User said "redirect URI ...:8080/callback".
    # We need a button that points to backend's /auth/login/google
    
    # Using markdown link styled as button
    login_url = "http://localhost:8080/auth/login/google"
    st.markdown(f'<a href="{login_url}" target="_self"><button style="padding: 10px 20px; font-size: 16px; cursor: pointer; background-color: #4285F4; color: white; border: none; border-radius: 5px;">Login with Google</button></a>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Dev Login")
    with st.expander("Developer Access (Local Only)"):
         # Keeping the form just in case, or for dev tokens
        with st.form("dev_login"):
             dev_token = st.text_input("Dev Token")
             if st.form_submit_button("Dev Login"):
                 st.error("Dev login deprecated in SSO flow, unless using mock tokens.")
