import streamlit as st
from supabase import AuthApiError, create_client

from config import public_key, url

def require_login() -> None:
    
    if st.session_state.get("user"):
        return

    st.title("Login")

    with st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")

    if submitted:
        assert url is not None
        assert public_key is not None
        
        client = create_client(url, public_key)
        try:
            res = client.auth.sign_in_with_password({"email": email, "password": password})
        except AuthApiError as e:
            st.error(e.message)
            st.stop()
        st.session_state["auth_client"] = client
        st.session_state["user"] = res.user
        st.rerun()

    st.stop()

def logout_button() -> None:
    if st.button("Log out"):
        st.session_state["auth_client"].auth.sign_out()
        st.session_state.clear()
        st.rerun()