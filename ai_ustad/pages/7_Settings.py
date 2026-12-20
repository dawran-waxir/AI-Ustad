import streamlit as st
from theme import setup_page, html
from ui_art import panel_title_html, esc

user = setup_page("Settings", "⚙️", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to access Settings.")
    if st.button("Go to Home / Sign In", key="settings_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

user_id = user["id"]
username = esc(user.get("username", "Learner"))
email = esc(user.get("email", "Not provided"))
role = esc(str(user.get("role", "Student")).title())

html(panel_title_html(f"Settings · {username}"))
st.caption("Manage your profile preferences, default language, and session controls.")

st.session_state.setdefault("user_preferences", {})
prefs = st.session_state["user_preferences"].setdefault(
    user_id,
    {
        "default_language": "English",
        "default_class": "KPK Class 9–10",
        "default_difficulty": "Mixed",
        "compact_mobile": True,
        "email_alerts": False,
    },
)

tab_profile, tab_prefs, tab_session = st.tabs(["Profile", "Preferences", "Session"])

with tab_profile:
    st.subheader("Account Information")
    c1, c2 = st.columns(2)
    with c1:
        st.text_input("Username", value=username, disabled=True, key="set_username")
        st.text_input("Role", value=role, disabled=True, key="set_role")
    with c2:
        st.text_input("Email", value=email, disabled=True, key="set_email")

with tab_prefs:
    st.subheader("Learning Defaults")
    with st.form("settings_prefs_form"):
        lang_options = ["English", "Urdu", "Pashto"]
        class_options = ["KPK Class 9–10", "KPK Class 5–8", "Testing Agency / Entry Test"]
        diff_options = ["Mixed", "Easy", "Medium", "Hard"]

        default_lang = st.selectbox(
            "Default Language",
            lang_options,
            index=lang_options.index(prefs["default_language"])
            if prefs["default_language"] in lang_options
            else 0,
        )
        default_class = st.selectbox(
            "Default Class / Track",
            class_options,
            index=class_options.index(prefs["default_class"])
            if prefs["default_class"] in class_options
            else 0,
        )
        default_diff = st.selectbox(
            "Default Quiz Difficulty",
            diff_options,
            index=diff_options.index(prefs["default_difficulty"])
            if prefs["default_difficulty"] in diff_options
            else 0,
        )
        compact_mobile = st.toggle(
