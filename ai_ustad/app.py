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
     import hashlib
import hmac
import io
import os
import secrets
import sqlite3
import time

import streamlit as st

# ---------------------------------------------------------------- config
st.set_page_config(page_title="AI Ustad", page_icon="📘", layout="centered")

DB_PATH = "ai_ustad.db"
MODEL = "claude-sonnet-4-6"
SESSION_DAYS = 30
TEAL, AMBER = "#0F6E56", "#EF9F27"

SYSTEM_PROMPT = (
    "You are AI Ustad, a friendly teacher for students of KPK classes 5 to 10. "
    "Reply in the same language the student uses (Urdu, Pashto or English). "
    "Explain simply, step by step, with short examples."
)

# ---------------------------------------------------------------- styling
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600&display=swap');
.stChatMessage p, .stChatMessage li, .stChatInput textarea {{
    font-family: 'Noto Naskh Arabic', 'Segoe UI', sans-serif;
    font-size: 1.2rem; line-height: 2;
    unicode-bidi: plaintext; text-align: start;   /* auto RTL / LTR */
}}
.stButton>button {{ border-radius: 12px; }}
.stButton>button[kind="primary"] {{ background:{TEAL}; border-color:{TEAL}; }}
.brand {{ text-align:center; margin-top:2rem; }}
.brand h1 {{ color:{TEAL}; margin-bottom:0; }}
.brand p {{ color:#666; }}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- database
def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@st.cache_resource
def init_db():
    c = db()
    c.executescript(
        """
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE, salt TEXT,
            pw_hash TEXT, is_guest INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS sessions(
            token TEXT PRIMARY KEY, user_id INTEGER, expires REAL);
        CREATE TABLE IF NOT EXISTS chats(
            id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, created REAL);
        CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY, chat_id INTEGER, role TEXT,
            content TEXT, ts REAL);
        """
    )
    c.commit()
    return True


init_db()


def hash_pw(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000).hex()


def create_session(user_id):
    token = secrets.token_urlsafe(32)
    c = db()
    c.execute(
        "INSERT INTO sessions VALUES(?,?,?)",
        (token, user_id, time.time() + SESSION_DAYS * 86400),
    )
    c.commit()
    st.query_params["t"] = token  # keeps login after refresh


def current_user():
    token = st.query_params.get("t")
    if not token:
        return None
    c = db()
    row = c.execute(
        "SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id "
        "WHERE s.token=? AND s.expires>?",
        (token, time.time()),
    ).fetchone()
    return row


def logout():
    token = st.query_params.get("t")
    if token:
        c = db()
        c.execute("DELETE FROM sessions WHERE token=?", (token,))
        c.commit()
    st.query_params.clear()
    st.session_state.clear()
    st.rerun()


def register(username, password):
    if len(username) < 3 or len(password) < 4:
        return "Username کم از کم 3 اور Password کم از کم 4 حروف کا ہو۔"
    salt = secrets.token_hex(8)
    c = db()
    try:
        cur = c.execute(
            "INSERT INTO users(username,salt,pw_hash) VALUES(?,?,?)",
            (username, salt, hash_pw(password, salt)),
        )
        c.commit()
    except sqlite3.IntegrityError:
        return "یہ Username پہلے سے موجود ہے۔"
    create_session(cur.lastrowid)
    return None


def login(username, password):
    row = db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if not row or not hmac.compare_digest(row["pw_hash"], hash_pw(password, row["salt"])):
        return "Username یا Password غلط ہے۔"
    create_session(row["id"])
    return None


def guest_start():
    c = db()
    cur = c.execute(
        "INSERT INTO users(username,is_guest) VALUES(?,1)",
        (f"guest_{secrets.token_hex(4)}",),
    )
    c.commit()
    create_session(cur.lastrowid)


# ---------------------------------------------------------------- chats
def list_chats(uid):
    return db().execute(
        "SELECT * FROM chats WHERE user_id=? ORDER BY created DESC", (uid,)
    ).fetchall()


def load_messages(chat_id):
    rows = db().execute(
        "SELECT role,content FROM messages WHERE chat_id=? ORDER BY id", (chat_id,)
    ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def new_chat_row(uid, title):
    c = db()
    cur = c.execute(
        "INSERT INTO chats(user_id,title,created) VALUES(?,?,?)",
        (uid, title[:40], time.time()),
    )
    c.commit()
    return cur.lastrowid


def save_message(chat_id, role, content):
    c = db()
    c.execute(
        "INSERT INTO messages(chat_id,role,content,ts) VALUES(?,?,?,?)",
        (chat_id, role, content, time.time()),
    )
    c.commit()


# ---------------------------------------------------------------- AI
def stream_answer(history):
    """Yield answer text pieces. Replace this function to use another AI."""
    import anthropic

    key = st.secrets.get("ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_API_KEY"))
    if not key:
        yield "⚠️ ANTHROPIC_API_KEY سیٹ نہیں ہے۔"
        return
    client = anthropic.Anthropic(api_key=key)
    with client.messages.stream(
        model=MODEL, max_tokens=1500, system=SYSTEM_PROMPT, messages=history
    ) as stream:
        for text in stream.text_stream:
            yield text


# ---------------------------------------------------------------- voice
VOICE_LANGS = {"اردو": "ur-PK", "پښتو": "ps-AF", "English": "en-US"}


def transcribe(audio_bytes, lang_code):
    try:
        import speech_recognition as sr

        r = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio_bytes)) as src:
            audio = r.record(src)
        return r.recognize_google(audio, language=lang_code)
    except Exception:
        return None


# ---------------------------------------------------------------- screens
def welcome_screen():
    st.markdown(
        """<div class="brand"><h1>📘 AI Ustad</h1>
        <p>Smart learning for every student</p></div>""",
        unsafe_allow_html=True,
    )
    st.write("")
    if st.button("🚀 شروع کریں (Guest)", type="primary", use_container_width=True):
        guest_start()
        st.rerun()

    with st.expander("اکاؤنٹ کے ساتھ داخل ہوں"):
        tab_in, tab_up = st.tabs(["Login", "Register"])
        with tab_in:
            u = st.text_input("Username", key="li_u")
            p = st.text_input("Password", type="password", key="li_p")
            if st.button("Login", use_container_width=True):
                err = login(u.strip(), p)
                if err:
                    st.error(err)
                else:
                    st.rerun()
        with tab_up:
            u = st.text_input("نیا Username", key="su_u")
            p = st.text_input("نیا Password", type="password", key="su_p")
            if st.button("Register", use_container_width=True):
                err = register(u.strip(), p)
                if err:
                    st.error(err)
                else:
                    st.rerun()


def sidebar(user):
    with st.sidebar:
        st.markdown(f"### 📘 AI Ustad")
        st.caption("مہمان" if user["is_guest"] else f"👤 {user['username']}")
        if st.button("➕ New Chat", type="primary", use_container_width=True):
            st.session_state.chat_id = None
            st.session_state.messages = []
            st.rerun()
        st.divider()
        st.caption("پرانی گفتگو")
        for ch in list_chats(user["id"]):
            active = ch["id"] == st.session_state.get("chat_id")
            if st.button(
                ("💬 " if not active else "👉 ") + ch["title"],
                key=f"chat_{ch['id']}",
                use_container_width=True,
            ):
                st.session_state.chat_id = ch["id"]
                st.session_state.messages = load_messages(ch["id"])
                st.rerun()
        st.divider()
        st.session_state.voice_lang = st.selectbox(
            "آواز کی زبان", list(VOICE_LANGS), key="vl"
        )
        if user["is_guest"]:
            st.info("Guest کی گفتگو صرف اسی براؤزر لنک پر محفوظ رہتی ہے۔")
        if st.button("Logout / Exit", use_container_width=True):
            logout()


def chat_screen(user):
    st.session_state.setdefault("chat_id", None)
    st.session_state.setdefault("messages", [])
    sidebar(user)

    st.markdown(f"<h3 style='color:{TEAL}'>📘 AI Ustad</h3>", unsafe_allow_html=True)
    if not st.session_state.messages:
        st.write("اپنا سوال نیچے لکھیں یا 🎤 سے بول کر پوچھیں۔")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    prompt = st.chat_input("اپنا سوال لکھیں…")

    audio = st.audio_input("🎤 آواز سے سوال پوچھیں")
    if audio is not None:
        data = audio.getvalue()
        sig = hashlib.md5(data).hexdigest()
        if st.session_state.get("last_audio") != sig:
            st.session_state.last_audio = sig
            text = transcribe(data, VOICE_LANGS[st.session_state.voice_lang])
            if text:
                prompt = text
            else:
                st.warning("آواز سمجھ نہیں آئی، دوبارہ کوشش کریں۔")

    if prompt:
        if st.session_state.chat_id is None:
            st.session_state.chat_id = new_chat_row(user["id"], prompt)
        cid = st.session_state.chat_id

        st.session_state.messages.append({"role": "user", "content": prompt})
        save_message(cid, "user", prompt)
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            answer = st.write_stream(stream_answer(st.session_state.messages))
        st.session_state.messages.append({"role": "assistant", "content": answer})
        save_message(cid, "assistant", answer)
        st.rerun()


# ---------------------------------------------------------------- main
user = current_user()
if user is None:
    welcome_screen()
else:
    chat_screen(user)
