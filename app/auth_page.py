import streamlit as st

from src.auth.service import authenticate, register


def require_login() -> dict:
    """Stop the page here unless someone is logged in."""
    if "user" in st.session_state:
        return st.session_state.user

    st.title("🛡️ AIShield")
    login_tab, signup_tab = st.tabs(["Login", "Sign up"])

    with login_tab, st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Login"):
            user = authenticate(email, password)
            if user:
                st.session_state.user = user
                st.rerun()
            st.error("Wrong email or password.")

    with signup_tab, st.form("signup"):
        name = st.text_input("Name")
        new_email = st.text_input("Email")
        new_password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm password", type="password")
        if st.form_submit_button("Create account"):
            try:
                register(name, new_email, new_password, confirm)
                st.success("Account created. Now log in.")
            except ValueError as exc:
                st.error(str(exc))

    st.stop()


def logout() -> None:
    st.session_state.clear()  # removes chat, history and results too