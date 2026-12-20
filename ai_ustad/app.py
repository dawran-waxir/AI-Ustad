import streamlit as st
from config import (GROQ_API_KEY, BOOTSTRAP_ADMIN_USERNAME, BOOTSTRAP_ADMIN_PASSWORD, BOOTSTRAP_ADMIN_EMAIL)
from database import init_db
from auth import (authenticate, bootstrap_admin, create_user, start_session, sign_out, EMAIL_RE,
                  email_configured, request_password_reset, reset_password_with_code)
from theme import setup_page, html
from ui_art import hero_html, esc

init_db()
bootstrap_admin(BOOTSTRAP_ADMIN_USERNAME, BOOTSTRAP_ADMIN_PASSWORD, BOOTSTRAP_ADMIN_EMAIL)
user = setup_page("Home", "📘", require=False)


def login_panel():
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        remember = st.checkbox("Keep me signed in on this device", value=True)
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        found = authenticate(username, password)
        if found:
            start_session(found, remember)
            st.rerun()
        else:
            st.error("Incorrect username/password or inactive account.")


def register_panel():
    with st.form("register_form"):
        username = st.text_input("Username (at least 3 characters)")
        email = st.text_input("Email (needed to recover your password)")
        password = st.text_input("Password (at least 10 characters)", type="password")
        confirm = st.text_input("Confirm password", type="password")
        submitted = st.form_submit_button("Create account", type="primary")
    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
        elif not EMAIL_RE.match(email.strip()):
            st.error("Please enter a valid email address. It is used if you forget your password.")
        else:
            try:
                create_user(username, password, email, "learner")
                found = authenticate(username, password)
                start_session(found, True)   # new members go straight in, no second login
                st.rerun()
            except Exception as exc:
                st.error(str(exc))


def forgot_panel():
    if not email_configured():
        st.info("Password reset by e-mail is not switched on yet. Please ask the AI Ustad administrator "
                "to reset your password.")
        return
    stage = st.session_state.get("reset_stage", 1)
    if stage == 1:
        with st.form("forgot_form"):
            who = st.text_input("Username or email")
            go = st.form_submit_button("Send reset code", type="primary")
        if go:
            result = request_password_reset(who)
            if result == "mail_error":
                st.error("The e-mail could not be sent. Please tell the administrator to check the SMTP settings.")
            else:
                st.session_state.reset_stage = 2
                st.session_state.reset_who = who.strip()
                st.rerun()
    else:
        st.success("If this account has an email address, a 6-digit code was sent to it. It works for 15 minutes.")
        with st.form("reset_form"):
            code = st.text_input("6-digit code", max_chars=6)
            new_pw = st.text_input("New password (at least 10 characters)", type="password")
            new_pw2 = st.text_input("Repeat new password", type="password")
            done = st.form_submit_button("Change password", type="primary")
        if done:
            if new_pw != new_pw2:
                st.error("The new passwords do not match.")
            else:
                ok, message = reset_password_with_code(st.session_state.get("reset_who", ""), code, new_pw)
                if ok:
                    st.session_state.pop("reset_stage", None)
                    st.session_state.pop("reset_who", None)
                    st.success(message)
                else:
                    st.error(message)
        if st.button("Start again", key="reset_restart"):
            st.session_state.pop("reset_stage", None)
            st.rerun()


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
                sign_out()
                st.rerun()
        else:
            html('<div class="au-auth-title">Start learning with AI Ustad</div>'
                 '<div class="au-auth-sub">Sign in or create a learner account.</div>')
            tab1, tab2, tab3 = st.tabs(["Sign in", "Register", "Forgot password"])
            with tab1:
                login_panel()
            with tab2:
                register_panel()
            with tab3:
                forgot_panel()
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
