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

html(panel_title_html("Settings - " + username))
st.caption("Manage your profile preferences, default language, and session controls.")

if "user_preferences" not in st.session_state:
    st.session_state["user_preferences"] = {}

if user_id not in st.session_state["user_preferences"]:
    st.session_state["user_preferences"][user_id] = {
        "default_language": "English",
        "default_class": "KPK Class 9-10",
        "default_difficulty": "Mixed",
        "compact_mobile": True,
        "email_alerts": False,
    }

prefs = st.session_state["user_preferences"][user_id]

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
        class_options = ["KPK Class 9-10", "KPK Class 5-8", "Testing Agency / Entry Test"]
        diff_options = ["Mixed", "Easy", "Medium", "Hard"]

        lang_idx = 0
        if prefs["default_language"] in lang_options:
            lang_idx = lang_options.index(prefs["default_language"])

        class_idx = 0
        if prefs["default_class"] in class_options:
            class_idx = class_options.index(prefs["default_class"])

        diff_idx = 0
        if prefs["default_difficulty"] in diff_options:
            diff_idx = diff_options.index(prefs["default_difficulty"])

        default_lang = st.selectbox("Default Language", lang_options, index=lang_idx)
        default_class = st.selectbox("Default Class / Track", class_options, index=class_idx)
        default_diff = st.selectbox("Default Quiz Difficulty", diff_options, index=diff_idx)
        compact_mobile = st.toggle("Compact mobile spacing", value=bool(prefs["compact_mobile"]))
        email_alerts = st.toggle("Enable quiz reminders", value=bool(prefs["email_alerts"]))

        save_prefs = st.form_submit_button("Save Preferences", type="primary")

    if save_prefs:
        st.session_state["user_preferences"][user_id] = {
            "default_language": default_lang,
            "default_class": default_class,
            "default_difficulty": default_diff,
            "compact_mobile": compact_mobile,
            "email_alerts": email_alerts,
        }
        st.success("Preferences updated for this session.")

with tab_session:
    st.subheader("Session & Sign Out")
    st.caption("Clear your active session to sign in with another account.")
    if st.button("Sign Out", key="settings_logout", type="primary"):
        for key in ("user", "global_query", "pdf_focus"):
            st.session_state.pop(key, None)
        st.success("Signed out. Returning to Home...")
        st.switch_page("app.py")
