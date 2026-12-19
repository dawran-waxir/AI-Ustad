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
    layout="wide",
)

LANG_META = {
    "English": {"dir": "ltr", "align": "left"},
    "Urdu": {"dir": "rtl", "align": "right"},
    "Pashto": {"dir": "rtl", "align": "right"},
}

st.session_state.setdefault("lang", "English")
st.session_state.setdefault("mode", "School Study")

lang_cfg = LANG_META.get(st.session_state.lang, LANG_META["English"])

st.markdown(
    f"""
    <style>
      .block-container {{
        padding-bottom: 5.5rem;
      }}
      [data-testid="stHeaderActionElements"] {{
        display: none;
      }}
      .ai-ustad-text {{
        direction: {lang_cfg["dir"]};
        text-align: {lang_cfg["align"]};
      }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

init_db()

bootstrap_admin(
    get_setting("BOOTSTRAP_ADMIN_USERNAME", "admin"),
    get_setting("BOOTSTRAP_ADMIN_PASSWORD", ""),
    get_setting("BOOTSTRAP_ADMIN_EMAIL", "admin@example.com"),
)

# --------------------------------------------------
# LOGIN PANEL
# --------------------------------------------------

def login_panel():
    st.subheader("Sign in")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", use_container_width=True)

    if submitted:
        user = authenticate(username.strip(), password)
        if user:
            st.session_state.user = user
            if user.get("preferred_language") in LANG_META:
                st.session_state.lang = user["preferred_language"]
            st.success("Signed in successfully.")
            st.rerun()
        else:
            st.error("Incorrect username/password or inactive account.")

# --------------------------------------------------
# REGISTRATION PANEL
# --------------------------------------------------

def register_panel():
    st.subheader("Create learner account")

    with st.form("register_form"):
        username = st.text_input("Username (at least 3 characters)")
        email = st.text_input("Email (optional)")
        password = st.text_input(
            "Password (at least 10 characters)",
            type="password",
        )
        confirm = st.text_input("Confirm password", type="password")
        submitted = st.form_submit_button(
            "Create account",
            use_container_width=True,
        )

    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
        else:
            try:
                create_user(
                    username.strip(),
                    password,
                    email.strip(),
                    "learner",
                )
                st.success("Account created. You can now sign in.")
            except Exception as exc:
                st.error(str(exc))

# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

st.markdown('<div class="ai-ustad-text">', unsafe_allow_html=True)
st.title("📘 AI Ustad")
st.caption(
    "Multilingual AI learning assistant & teaching-post preparation "
    "(KPK Classes 5–10)"
)
st.markdown("</div>", unsafe_allow_html=True)

col_lang, col_mode = st.columns(2)
with col_lang:
    lang_options = list(LANG_META.keys())
    st.session_state.lang = st.selectbox(
        "Language",
        lang_options,
        index=lang_options.index(st.session_state.lang),
    )
with col_mode:
    mode_options = ["School Study", "Teaching-Post Preparation"]
    st.session_state.mode = st.selectbox(
        "Learning mode",
        mode_options,
        index=mode_options.index(st.session_state.mode),
    )

with st.expander("Independence & affiliation notice"):
    st.caption(
        "AI Ustad is an independent learning tool. It is not affiliated "
        "with ETEA, FPSC, KPPSC or any government department."
    )

# --------------------------------------------------
# USER DASHBOARD OR AUTHENTICATION
# --------------------------------------------------

user = st.session_state.get("user")

if user:
    if not GROQ_API_KEY:
        st.warning(
            "Groq API key is not configured. Saved content and quizzes "
            "still work; live AI answers and MCQ generation need GROQ_API_KEY."
        )

    st.success(f"Welcome, {user['username']} · Role: {user['role']}")
    st.caption(
        f"Active settings: {st.session_state.lang} · {st.session_state.mode}"
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Teaching-post & KPK prep")
        st.write(
            "Select KPK Classes 5–10, subject and chapter for summaries, "
            "revision notes and practice MCQs."
        )
    with col2:
        st.markdown("### Textbook AI Tutor")
        st.write(
            "Ask textbook-grounded questions, check page references "
            "and review explanations."
        )

    if st.button("Sign out"):
        st.session_state.pop("user", None)
        st.rerun()
else:
    tab1, tab2 = st.tabs(["Sign in", "Register"])
    with tab1:
        login_panel()
    with tab2:
        register_panel()

# --------------------------------------------------
# FIRST-TIME SETUP (ADMINS ONLY)
# --------------------------------------------------

if user and user.get("role") in ("admin", "super_admin"):
    with st.expander("First-time setup", expanded=False):
        st.markdown(
            """
            1. Configure your environment variables.
            2. Add your Groq API key.
            3. Set a strong administrator password.
            4. Install dependencies using requirements.txt.
            5. Deploy the application.
            6. The first run creates the administrator account
               if BOOTSTRAP_ADMIN_PASSWORD is configured.
            """
        )
