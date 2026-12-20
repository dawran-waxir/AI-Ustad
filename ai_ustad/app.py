import streamlit as st

from auth import authenticate, bootstrap_admin, create_user
from config import (
    BOOTSTRAP_ADMIN_EMAIL,
    BOOTSTRAP_ADMIN_PASSWORD,
    BOOTSTRAP_ADMIN_USERNAME,
    GROQ_API_KEY,
)
from database import init_db
from theme import html, setup_page
from ui_art import esc, hero_html

init_db()
bootstrap_admin(
    BOOTSTRAP_ADMIN_USERNAME,
    BOOTSTRAP_ADMIN_PASSWORD,
    BOOTSTRAP_ADMIN_EMAIL,
)
user = setup_page("Home", "📘", require=False)


def login_panel():
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign In", type="primary")

    if submitted:
        if not username.strip() or not password:
            st.error("Enter both username and password.")
            return
        auth_user = authenticate(username.strip(), password)
        if auth_user:
            st.session_state["user"] = auth_user
            st.success("Signed in.")
            st.rerun()
        else:
            st.error("Invalid credentials.")


def register_panel():
    with st.form("register_form"):
        username = st.text_input("Choose a username", key="reg_username")
        email = st.text_input("Email (optional)", key="reg_email")
        password = st.text_input("Choose a password", type="password", key="reg_password")
        submitted = st.form_submit_button("Create Account", type="primary")

    if submitted:
        if not username.strip() or not password:
            st.error("Username and password are required.")
            return
        created = create_user(
            username.strip(),
            password,
            email.strip() or None,
        )
        if created:
            st.success("Account created. You can sign in now.")
        else:
            st.error("Could not create account. That username may already exist.")


try:
    html(hero_html())
except TypeError:
    st.markdown("## AI Ustad")
    st.caption("Multilingual learning, KPK syllabus practice, and testing-agency prep.")

if not GROQ_API_KEY:
    st.caption("Tip: Add GROQ_API_KEY in Streamlit Secrets or environment to enable AI generation.")

if user:
    username = esc(user.get("username", "Learner"))
    st.success(f"Signed in as {username}.")
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("Open Dashboard", key="home_dash", type="primary"):
            st.switch_page("pages/1_Dashboard.py")
    with c2:
        if st.button("Quiz Center", key="home_quiz"):
            st.switch_page("pages/3_Quiz_Center.py")
    with c3:
        if st.button("Sign Out", key="home_logout"):
            for key in ("user", "global_query", "pdf_focus"):
                st.session_state.pop(key, None)
            st.rerun()
else:
    tab_login, tab_register = st.tabs(["Sign In", "Register"])
    with tab_login:
        login_panel()
    with tab_register:
        register_panel()

st.caption(
    "AI Ustad is an independent learning workspace and is not affiliated with "
    "ETEA, FPSC, KPPSC, or any government department."
)
