import streamlit as st
from config import GROQ_API_KEY, GROQ_MODEL
from database import get_db
from theme import setup_page, page_header
from auth import sign_out, change_password, verify_password, EMAIL_RE

user = setup_page("Settings", "⚙️")
page_header("Settings", "Your account and learning preferences.")

LANGUAGES = ["English", "Urdu", "Pashto"]

with st.container(key="panel_account"):
    st.markdown("**Account**")
    st.write(f"Username: `{user['username']}`")
    st.write(f"Role: `{user['role']}`")
    if user.get("email"):
        st.write(f"Email: `{user['email']}`")
    else:
        st.info("No email on this account. Add one so you can reset your password if you forget it.")
    with st.form("email_form", clear_on_submit=True):
        new_email = st.text_input("Add or change email")
        email_pw = st.text_input("Your password (to confirm)", type="password")
        email_submit = st.form_submit_button("Save email", type="primary")
    if email_submit:
        new_email = new_email.strip()
        with get_db() as conn:
            row = conn.execute("SELECT password_hash FROM users WHERE id=?", (user["id"],)).fetchone()
        if not EMAIL_RE.match(new_email):
            st.error("Please enter a valid email address.")
        elif not row or not verify_password(email_pw, row["password_hash"]):
            st.error("Password is incorrect.")
        else:
            with get_db() as conn:
                conn.execute("UPDATE users SET email=? WHERE id=?", (new_email, user["id"]))
            st.session_state.user = {**user, "email": new_email}
            st.success("Email saved. You can now use Forgot password.")
            st.rerun()

with st.container(key="panel_prefs"):
    st.markdown("**Learning preferences**")
    current = user.get("preferred_language") or "English"
    language = st.selectbox("Preferred language", LANGUAGES,
                            index=LANGUAGES.index(current) if current in LANGUAGES else 0)
    if st.button("Save preferences", type="primary", icon=":material/save:"):
        with get_db() as conn:
            conn.execute("UPDATE users SET preferred_language=? WHERE id=?", (language, user["id"]))
        st.session_state.user = {**user, "preferred_language": language}
        st.success("Preferences saved.")

with st.container(key="panel_security"):
    st.markdown("**Change password**")
    with st.form("change_pw_form", clear_on_submit=True):
        cur_pw = st.text_input("Current password", type="password")
        new_pw = st.text_input("New password (at least 10 characters)", type="password")
        new_pw2 = st.text_input("Repeat new password", type="password")
        pw_submit = st.form_submit_button("Update password", type="primary")
    if pw_submit:
        if new_pw != new_pw2:
            st.error("The new passwords do not match.")
        else:
            try:
                change_password(user["id"], cur_pw, new_pw)
                st.success("Password updated. Please sign in again with the new password.")
                sign_out()
            except Exception as exc:
                st.error(str(exc))

with st.container(key="panel_system"):
    st.markdown("**AI service**")
    if GROQ_API_KEY:
        st.write(f"Groq is configured · model `{GROQ_MODEL}`")
    else:
        st.warning("GROQ_API_KEY is not set. AI answers, summaries and quiz generation are disabled.")

if st.button("Sign out", icon=":material/logout:"):
    sign_out()
    st.switch_page("app.py")
