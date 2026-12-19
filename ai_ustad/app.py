import streamlit as st
from urllib.parse import quote_plus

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

# Per-language display settings (direction, alignment, fonts, size).
LANG_META = {
    "English": {
        "dir": "ltr",
        "align": "left",
        "body_font": "'Plus Jakarta Sans', system-ui, sans-serif",
        "head_font": "'Bricolage Grotesque', 'Plus Jakarta Sans', sans-serif",
        "size": "1rem",
        "lh": "1.6",
    },
    "Urdu": {
        "dir": "rtl",
        "align": "right",
        "body_font": "'Noto Nastaliq Urdu', 'Noto Naskh Arabic', serif",
        "head_font": "'Noto Nastaliq Urdu', 'Noto Naskh Arabic', serif",
        "size": "1.12rem",
        "lh": "2.2",
    },
    "Pashto": {
        "dir": "rtl",
        "align": "right",
        "body_font": "'Noto Naskh Arabic', 'Noto Nastaliq Urdu', serif",
        "head_font": "'Noto Naskh Arabic', 'Noto Nastaliq Urdu', serif",
        "size": "1.2rem",
        "lh": "1.9",
    },
}

# --------------------------------------------------
# KPK TEXTBOOK LINKS (Classes 5-10)
# Direct links below were verified. For anything not listed, a search
# link is generated automatically so no link is ever guessed.
# To add a link: put ("Subject", "https://...") in the class list.
# --------------------------------------------------

OFFICIAL_TBB_URL = "https://kpese.gov.pk/textbook-board-tbb/"
TALEEM360_KPK = "https://www.taleem360.com/categories/text-books-kpk"
USTAD360_KPK = "https://ustad360.com/?p=340"

KPK_CLASSES = [5, 6, 7, 8, 9, 10]

# class -> list of (label, url)
TEXTBOOK_LINKS = {
    5: [
        ("English", "https://www.taleem360.com/5th-class-english-kpk-text-book-pdf-2qy"),
        ("General Science", "https://www.taleem360.com/class-5th-general-science-kpk-text-book-pdf-xak"),
        ("Mathematics", "https://www.taleem360.com/5th-class-maths-kpk-board-text-book-pdf-jcg"),
        ("Urdu", "https://www.taleem360.com/class-5-urdu-kpk-board-text-book-pdf-snb"),
        ("Pashto", "https://www.taleem360.com/class-5th-pashto-kpk-text-book-pdf-xij"),
    ],
    6: [
        (
            "All Class 6 books (History, Maths, Islamiat, Urdu...)",
            "https://www.taleem360.com/books/explore?author=KPTBB&page=2",
        ),
    ],
    7: [],
    8: [],
    9: [
        ("General Science", "https://www.ilmkidunya.com/9th-class/books/general_science-kpk-board"),
    ],
    10: [
        ("Mathematics", "https://www.ilmkidunya.com/10th-class/books/math-kpk-board"),
        ("Chemistry", "https://www.ilmkidunya.com/10th-class/books/chemistry-kpk-board"),
        ("English", "https://www.ilmkidunya.com/10th-class/books/english-kpk-board"),
        ("Physics", "https://www.ilmkidunya.com/10th-class/books/physics-kpk-board"),
    ],
}


def textbook_search_url(class_no, subject=""):
    """Always-valid fallback: a web search for the KPTBB book."""
    query = f"KPK KPTBB class {class_no} {subject} textbook pdf".replace("  ", " ")
    return "https://www.google.com/search?q=" + quote_plus(query)


# Language and learning mode are no longer chosen on the Home page.
# Defaults are kept so the other pages that read them keep working.
st.session_state.setdefault("lang", "English")
st.session_state.setdefault("mode", "School Study")

# Account categories. Admin accounts can only be created by the server
# (bootstrap_admin), never through public registration.
ROLE_LABELS = {
    "student": "Student",
    "teacher": "Teacher",
    "candidate": "Candidate",
    "admin": "Admin",
}
REGISTERABLE_ROLES = ["student", "teacher", "candidate"]


def normalize_role(role):
    """Map stored roles onto the four categories (old 'learner' = student)."""
    role = (role or "").strip().lower()
    if role == "learner":
        return "student"
    if role == "super_admin":
        return "admin"
    if role == "reviewer":
        return "teacher"
    return role


lang_cfg = LANG_META.get(st.session_state.lang, LANG_META["English"])

# --------------------------------------------------
# DESIGN SYSTEM (CSS)
# Ink green + pencil yellow + margin red, taken from a school exercise book.
# Works in both light and dark Streamlit themes.
# --------------------------------------------------

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@400;600;700&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap');

:root {
  --au-ink: #0F3D36;
  --au-ink-2: #165247;
  --au-leaf: #1FA37A;
  --au-leaf-dark: #168561;
  --au-pencil: #F2B33D;
  --au-margin: #E4675A;
  --au-line: color-mix(in srgb, currentColor 16%, transparent);
  --au-soft: color-mix(in srgb, currentColor 5%, transparent);
  --au-radius: 14px;
}

/* ---------- Base layout ---------- */
.stApp, .stApp :is(p, label, input, textarea, button, li, h2, h3, h4) {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.block-container,
[data-testid="stMainBlockContainer"] {
  max-width: 880px;
  margin-inline: auto;
  padding-top: 2rem;
  padding-bottom: 5.5rem;
}
[data-testid="stHeaderActionElements"],
#MainMenu,
footer {
  display: none !important;
}
[data-testid="stHeader"] {
  background: transparent;
}

/* ---------- Hero: exercise-book page ---------- */
.au-hero {
  position: relative;
  overflow: hidden;
  margin-bottom: 1.5rem;
  padding: 2.2rem 2rem 2.2rem 5rem;
  border-radius: 20px;
  color: #F4FBF8;
  background:
    repeating-linear-gradient(
      to bottom,
      transparent 0 33px,
      rgba(255, 255, 255, 0.08) 33px 34px
    ),
    var(--au-ink);
  box-shadow: 0 12px 32px -12px rgba(15, 61, 54, 0.55);
}
.au-hero::before {              /* red margin line of a notebook */
  content: "";
  position: absolute;
  inset-block: 0;
  inset-inline-start: 3.4rem;
  width: 2px;
  background: rgba(228, 103, 90, 0.7);
}
.au-hero h1 {
  margin: 0;
  padding: 0;
  font-family: 'Bricolage Grotesque', 'Plus Jakarta Sans', sans-serif;
  font-weight: 800;
  font-size: clamp(2.1rem, 6vw, 3.1rem);
  line-height: 1.1;
  letter-spacing: -0.02em;
  color: #FFFFFF;
}
.au-hero h1::after {            /* pencil stroke */
  content: "";
  display: block;
  width: 64px;
  height: 5px;
  margin-top: 0.7rem;
  border-radius: 3px;
  background: var(--au-pencil);
}
.au-hero p {
  margin: 0.9rem 0 0;
  max-width: 34rem;
  color: rgba(244, 251, 248, 0.82);
}

/* ---------- Language-aware text ---------- */
.ai-ustad-text {
  direction: __DIR__;
  text-align: __ALIGN__;
}
.ai-ustad-text p,
.ai-ustad-text h3 {
  font-family: __BODY_FONT__;
  font-size: __SIZE__;
  line-height: __LH__;
}
.ai-ustad-text h3 {
  font-family: __HEAD_FONT__;
}

/* ---------- Form controls ---------- */
.stApp label p {
  font-weight: 600;
  font-size: 0.88rem;
}
[data-baseweb="select"] > div,
[data-baseweb="input"],
[data-baseweb="base-input"] {
  border-radius: 10px !important;
}
[data-baseweb="input"],
[data-baseweb="select"] > div {
  border-color: var(--au-line) !important;
  transition: border-color 0.15s, box-shadow 0.15s;
}
[data-baseweb="input"]:focus-within,
[data-baseweb="select"] > div:focus-within {
  border-color: var(--au-leaf) !important;
  box-shadow: 0 0 0 3px rgba(31, 163, 122, 0.28);
}

[data-testid="stForm"] {
  padding: 1.4rem 1.4rem 1.2rem;
  border: 1px solid var(--au-line);
  border-radius: 16px;
  background: var(--au-soft);
}

/* Form submit = main action (filled). Other buttons = outline. */
[data-testid="stFormSubmitButton"] button {
  min-height: 2.9rem;
  border: none;
  border-radius: 10px;
  font-weight: 700;
  color: #FFFFFF;
  background: var(--au-leaf);
  transition: background 0.15s, transform 0.1s;
}
[data-testid="stFormSubmitButton"] button:hover {
  background: var(--au-leaf-dark);
  color: #FFFFFF;
}
[data-testid="stFormSubmitButton"] button:active {
  transform: translateY(1px);
}
.stButton button {
  min-height: 2.7rem;
  padding-inline: 1.4rem;
  border: 1.5px solid var(--au-leaf);
  border-radius: 10px;
  font-weight: 600;
  background: transparent;
  transition: background 0.15s;
}
.stButton button:hover {
  border-color: var(--au-leaf);
  background: rgba(31, 163, 122, 0.12);
}

/* ---------- Sign in / Register switch (segmented control) ---------- */
[data-testid="stRadio"] [role="radiogroup"] {
  display: flex;
  flex-wrap: nowrap;
  gap: 4px;
  width: 100%;
  padding: 4px;
  border-radius: 12px;
  background: var(--au-soft);
  border: 1px solid var(--au-line);
}
[data-testid="stRadio"] label[data-baseweb="radio"] {
  flex: 1;
  justify-content: center;
  margin: 0;
  padding: 0.55rem 0.5rem;
  border-radius: 9px;
  cursor: pointer;
  transition: background 0.15s;
}
[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {
  display: none;               /* hide the round radio dot */
}
[data-testid="stRadio"] label[data-baseweb="radio"] > div:last-child {
  margin: 0;
}
[data-testid="stRadio"] label[data-baseweb="radio"] p {
  font-weight: 600;
  text-align: center;
}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
  background: var(--au-leaf);
}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {
  color: #FFFFFF;
}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:focus-visible) {
  outline: 3px solid var(--au-pencil);
}
[data-testid="stRadio"] + div,
.au-auth-gap {
  margin-top: 1rem;
}

/* ---------- Expanders and alerts ---------- */
[data-testid="stExpander"] details {
  border: 1px solid var(--au-line);
  border-radius: 12px;
  background: var(--au-soft);
}
[data-testid="stExpander"] summary {
  font-weight: 600;
}
[data-testid="stAlert"] {
  border-radius: 12px;
}

/* ---------- Dashboard feature cards ---------- */
.au-card {
  height: 100%;
  min-height: 11rem;
  padding: 1.3rem 1.3rem 1.1rem;
  border: 1px solid var(--au-line);
  border-inline-start: 5px solid var(--au-leaf);
  border-radius: 16px;
  background: var(--au-soft);
}
.au-card.au-card-alt {
  border-inline-start-color: var(--au-pencil);
}
.au-card-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.6rem;
  height: 2.6rem;
  margin-bottom: 0.6rem;
  border-radius: 10px;
  font-size: 1.4rem;
  background: rgba(31, 163, 122, 0.16);
}
.au-card-alt .au-card-icon {
  background: rgba(242, 179, 61, 0.22);
}
.au-card h3 {
  margin: 0 0 0.4rem;
  padding: 0;
  font-size: 1.15rem;
  font-weight: 700;
}
.au-card p {
  margin: 0;
  opacity: 0.85;
}

/* ---------- Accessibility ---------- */
:focus-visible {
  outline: 3px solid var(--au-pencil) !important;
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  * { transition: none !important; }
}

/* ---------- Mobile ---------- */
@media (max-width: 640px) {
  .block-container,
  [data-testid="stMainBlockContainer"] {
    padding: 1rem 0.9rem 5.5rem;
  }
  .au-hero {
    padding: 1.6rem 1.2rem 1.6rem 3.2rem;
    border-radius: 16px;
  }
  .au-hero::before {
    inset-inline-start: 2.1rem;
  }
  [data-testid="stForm"] {
    padding: 1rem;
  }
  .au-card {
    min-height: 0;
  }
}
</style>
"""

# RTL hero: swap the notebook margin side by mirroring the padding.
RTL_CSS = """
<style>
.au-hero[dir="rtl"] { padding: 2.2rem 5rem 2.2rem 2rem; }
@media (max-width: 640px) {
  .au-hero[dir="rtl"] { padding: 1.6rem 3.2rem 1.6rem 1.2rem; }
}
</style>
"""

css = (
    BASE_CSS.replace("__DIR__", lang_cfg["dir"])
    .replace("__ALIGN__", lang_cfg["align"])
    .replace("__BODY_FONT__", lang_cfg["body_font"])
    .replace("__HEAD_FONT__", lang_cfg["head_font"])
    .replace("__SIZE__", lang_cfg["size"])
    .replace("__LH__", lang_cfg["lh"])
)
st.markdown(css, unsafe_allow_html=True)
if lang_cfg["dir"] == "rtl":
    st.markdown(RTL_CSS, unsafe_allow_html=True)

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

    flash = st.session_state.pop("flash", None)
    if flash:
        st.success(flash)

    with st.form("login_form"):
        username = st.text_input(
            "Username",
            value=st.session_state.pop("prefill_username", ""),
        )
        category = st.selectbox(
            "Sign in as",
            list(ROLE_LABELS.keys()),
            format_func=lambda r: ROLE_LABELS[r],
        )
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", use_container_width=True)

    if submitted:
        user = authenticate(username.strip(), password)
        if user and normalize_role(user.get("role")) != category:
            st.error(
                f"This account is not a {ROLE_LABELS[category]} account. "
                "Please choose the correct category."
            )
        elif user:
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
    st.subheader("Create account")

    with st.form("register_form"):
        category = st.selectbox(
            "Register as",
            REGISTERABLE_ROLES,
            format_func=lambda r: ROLE_LABELS[r],
        )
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
        if category not in REGISTERABLE_ROLES:
            st.error("Invalid account category.")
        elif password != confirm:
            st.error("Passwords do not match.")
        else:
            try:
                create_user(
                    username.strip(),
                    password,
                    email.strip(),
                    category,
                )
            except Exception as exc:
                st.error(str(exc))
            else:
                # Send the new user straight to the Sign in view.
                st.session_state["auth_view_next"] = "Sign in"
                st.session_state["prefill_username"] = username.strip()
                st.session_state["flash"] = (
                    "Account created. You can now sign in."
                )
                st.rerun()

# --------------------------------------------------
# TEXTBOOK LINKS PANEL
# --------------------------------------------------

def textbook_panel():
    with st.expander("📚 KPK Textbooks (Class 5–10)", expanded=False):
        sel_class = st.selectbox(
            "Class",
            KPK_CLASSES,
            format_func=lambda c: f"Class {c}",
            key="textbook_class",
        )

        links = TEXTBOOK_LINKS.get(sel_class, [])
        if links:
            for label, url in links:
                st.markdown(f"- [{label}]({url})")
        else:
            st.info("Direct links for this class are not added yet.")

        st.markdown(
            f"- [Search all Class {sel_class} books]"
            f"({textbook_search_url(sel_class)})"
        )
        st.markdown(
            f"**More sources:** [Official KPK Textbook Board]({OFFICIAL_TBB_URL}) · "
            f"[Taleem360]({TALEEM360_KPK}) · [Ustad360]({USTAD360_KPK})"
        )

# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

st.markdown(
    f"""
    <div class="au-hero ai-ustad-text" dir="{lang_cfg["dir"]}">
      <h1>📘 AI Ustad</h1>
      <p>Multilingual AI learning assistant &amp; teaching-post preparation
      (KPK Classes 5–10)</p>
    </div>
    """,
    unsafe_allow_html=True,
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

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        st.markdown(
            """
            <div class="au-card ai-ustad-text">
              <div class="au-card-icon">🎓</div>
              <h3>Teaching-post &amp; KPK prep</h3>
              <p>Select KPK Classes 5–10, subject and chapter for summaries,
              revision notes and practice MCQs.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="au-card au-card-alt ai-ustad-text">
              <div class="au-card-icon">📖</div>
              <h3>Textbook AI Tutor</h3>
              <p>Ask textbook-grounded questions, check page references
              and review explanations.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    textbook_panel()

    if st.button("Sign out"):
        st.session_state.pop("user", None)
        st.rerun()
else:
    # Apply a pending view change (e.g. after registration) before the
    # switch is created, so Streamlit allows updating its value.
    if "auth_view_next" in st.session_state:
        st.session_state["auth_view"] = st.session_state.pop("auth_view_next")
    st.session_state.setdefault("auth_view", "Sign in")

    auth_view = st.radio(
        "Account",
        ["Sign in", "Register"],
        horizontal=True,
        label_visibility="collapsed",
        key="auth_view",
    )
    st.markdown('<div class="au-auth-gap"></div>', unsafe_allow_html=True)

    if auth_view == "Sign in":
        login_panel()
    else:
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
