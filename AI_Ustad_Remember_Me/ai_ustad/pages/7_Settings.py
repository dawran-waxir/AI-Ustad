import streamlit as st
from config import GROQ_API_KEY, GROQ_MODEL
from database import get_db
from theme import setup_page, page_header
from auth import sign_out

user = setup_page("Settings", "⚙️")
page_header("Settings", "Your account and learning preferences.")

LANGUAGES = ["English", "Urdu", "Pashto"]

with st.container(key="panel_account"):
    st.markdown("**Account**")
    st.write(f"Username: `{user['username']}`")
    st.write(f"Role: `{user['role']}`")
    if user.get("email"):
        st.write(f"Email: `{user['email']}`")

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

with st.container(key="panel_system"):
    st.markdown("**AI service**")
    if GROQ_API_KEY:
        st.write(f"Groq is configured · model `{GROQ_MODEL}`")
    else:
        st.warning("GROQ_API_KEY is not set. AI answers, summaries and quiz generation are disabled.")

if st.button("Sign out", icon=":material/logout:"):
    sign_out()
    st.switch_page("app.py")
