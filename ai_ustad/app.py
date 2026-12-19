
import os
import streamlit as st

from config import GROQ_API_KEY, get_setting
from database import init_db
from auth import authenticate, bootstrap_admin, create_user


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Ustad",
    page_icon="📘",
    layout="wide"
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

init_db()

# Bootstrap administrator using environment settings
bootstrap_admin(
    get_setting("BOOTSTRAP_ADMIN_USERNAME", "admin"),
    get_setting("BOOTSTRAP_ADMIN_PASSWORD", ""),
    get_setting("BOOTSTRAP_ADMIN_EMAIL", "admin@example.com")
)


# --------------------------------------------------
# LOGIN PANEL
# --------------------------------------------------

def login_panel():
    st.subheader("Sign in")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Sign in",
            use_container_width=True
        )

    if submitted:
        user = authenticate(username, password)

        if user:
            st.session_state.user = user
            st.success("Signed in successfully.")
            st.rerun()
        else:
            st.error(
                "Incorrect username/password or inactive account."
            )


# --------------------------------------------------
# REGISTRATION PANEL
# --------------------------------------------------

def register_panel():
    st.subheader("Create learner account")

    with st.form("register_form"):
        username = st.text_input(
            "Username (at least 3 characters)"
        )

        email = st.text_input("Email (optional)")

        password = st.text_input(
            "Password (at least 10 characters)",
            type="password"
        )

        confirm = st.text_input(
            "Confirm password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Create account",
            use_container_width=True
        )

    if submitted:

        if password != confirm:
            st.error("Passwords do not match.")

        else:
            try:
                create_user(
                    username,
                    password,
                    email,
                    "learner"
                )

                st.success(
                    "Account created. You can now sign in."
                )

            except Exception as exc:
                st.error(str(exc))


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

st.title("📘 AI Ustad")

st.caption(
    "Multilingual AI learning and government-jobs preparation platform"
)

st.info(
    "AI Ustad is an independent learning tool. "
    "It is not affiliated with ETEA, FPSC, KPPSC "
    "or any government department."
)


# --------------------------------------------------
# GROQ API STATUS
# --------------------------------------------------

if not GROQ_API_KEY:
    st.warning(
        "Groq API key is not configured. "
        "Account, catalogue and saved-content features work; "
        "AI answers and AI quiz generation need GROQ_API_KEY."
    )


# --------------------------------------------------
# USER DASHBOARD
# --------------------------------------------------

user = st.session_state.get("user")

if user:

    st.success(
        f"Welcome, {user['username']} · Role: {user['role']}"
    )

    st.write(
        "Use the pages in the left sidebar to prepare for jobs, "
        "study PDFs, practise quizzes, browse resources "
        "and review progress."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Government-job preparation")
        st.write(
            "Choose a job category, recruiting organisation, "
            "post and available syllabus."
        )

    with col2:
        st.markdown("### PDF AI Tutor")
        st.write(
            "Upload a text-based PDF, ask questions "
            "and receive page-aware explanations."
        )

    if st.button("Sign out"):
        st.session_state.pop("user", None)
        st.rerun()


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

else:

    tab1, tab2 = st.tabs(["Sign in", "Register"])

    with tab1:
        login_panel()

    with tab2:
        register_panel()


# --------------------------------------------------
# FIRST-TIME SETUP
# --------------------------------------------------

with st.expander("First-time setup"):

    st.markdown("""
    1. Configure your environment variables.
    2. Add your Groq API key.
    3. Set a strong administrator password.
    4. Install dependencies using requirements.txt.
    5. Deploy the application.
    6. The first run creates the administrator account
       if BOOTSTRAP_ADMIN_PASSWORD is configured.
    """)
