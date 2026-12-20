import streamlit as st
from config import (GROQ_API_KEY, BOOTSTRAP_ADMIN_USERNAME, BOOTSTRAP_ADMIN_PASSWORD, BOOTSTRAP_ADMIN_EMAIL)
from database import init_db
from auth import authenticate, bootstrap_admin, create_user
from theme import setup_page, html
from ui_art import hero_html, esc

init_db()
bootstrap_admin(BOOTSTRAP_ADMIN_USERNAME, BOOTSTRAP_ADMIN_PASSWORD, BOOTSTRAP_ADMIN_EMAIL)
user = setup_page("Home", "📘", require=False)


def login_panel():
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        found = authenticate(username, password)
        if found:
            st.session_state.user = found
            st.session_state.pop("show_login_after_register", None)
            st.rerun()
        else:
            st.error("Incorrect username/password or inactive account.")


def register_panel():
    with st.form("register_form"):
        username = st.text_input("Username (at least 3 characters)")
        email = st.text_input("Email (optional)")
        password = st.text_input("Password (at least 10 characters)", type="password")
        confirm = st.text_input("Confirm password", type="password")
        submitted = st.form_submit_button("Create account", type="primary")
    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
        else:
            try:
                create_user(username, password, email, "learner")
                # Switch to the sign-in form after successful registration.
                st.session_state["show_login_after_register"] = True
                st.rerun()
            except Exception as exc:
                st.error(str(exc))


left, right = st.columns([1.15, 1], gap="large")
with left:
    html(hero_html())

with right:
    with st.container(key="auth_card"):
        if user:
            html(f'<div class="au-auth-title">Welcome back, {esc(user["username"])}</div>'
                 f'<div class="au-auth-sub">Signed in as {esc(user["role"])}. Pick up where you left off.</div>')
            if st.button("Open dashboard", type="primary", icon=":material/dashboard:", key="home_dash"):
                st.switch_page("pages/0_Dashboard.py")
            if st.button("Sign out", key="home_signout", icon=":material/logout:"):
                st.session_state.pop("user", None)
                st.rerun()
        else:
            html('<div class="au-auth-title">Start learning with AI Ustad</div>'
                 '<div class="au-auth-sub">Sign in or create a learner account.</div>')
            if st.session_state.get("show_login_after_register", False):
                st.success("Account created successfully. Please sign in with your new account.")
                login_panel()
                if st.button("Create another account", key="back_to_register"):
                    st.session_state["show_login_after_register"] = False
                    st.rerun()
            else:
                tab1, tab2 = st.tabs(["Sign in", "Register"])
                with tab1:
                    login_panel()
                with tab2:
                    register_panel()
    if not GROQ_API_KEY:
        st.warning("Groq API key is not configured. Account, catalogue and saved-content features work; "
                   "AI answers and AI quiz generation need GROQ_API_KEY.")
    html('<div class="au-note">AI Ustad is an independent learning tool. It is not affiliated with ETEA, FPSC, '
         'KPPSC or any government department.</div>')
    with st.expander("First-time setup"):
        st.markdown("""
1. Copy `.env.example` to `.env`.
2. Add your Groq API key and set a strong administrator password.
3. Run `pip install -r requirements.txt`.
4. Start the app with `streamlit run app.py`.
5. The first run creates the administrator account if `BOOTSTRAP_ADMIN_PASSWORD` is set.
""")
