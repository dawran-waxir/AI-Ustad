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

CLASSES = ["Class 5", "Class 6", "Class 7", "Class 8", "Class 9", "Class 10"]
SUBJECTS = ["Mathematics", "Physics", "Chemistry", "Biology", "English", "Urdu", "Pashto", "Islamiat", "Computer Science"]
ANSWER_LANGS = ["اردو", "پښتو", "English"]
MODES = {
    "Simple Explanation": "Explain simply with short examples.",
    "Step by Step": "Solve and explain step by step.",
    "Quiz Me": "After a short explanation, ask 3 quiz questions.",
    "Exam Preparation": "Give exam-style answers and important points.",
}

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
def build_system_prompt():
    ss = st.session_state
    return (
        SYSTEM_PROMPT
        + f" Student level: {ss.get('cls', CLASSES[0])}, subject: {ss.get('subject', SUBJECTS[0])}. "
        + f"Always answer in {ss.get('ans_lang', ANSWER_LANGS[0])}. "
        + MODES[ss.get("mode", "Simple Explanation")]
    )


def stream_answer(history):
    """Yield answer text pieces. Replace this function to use another AI."""
    import anthropic

    key = st.secrets.get("ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_API_KEY"))
    if not key:
        yield "⚠️ ANTHROPIC_API_KEY سیٹ نہیں ہے۔"
        return
    client = anthropic.Anthropic(api_key=key)
    with client.messages.stream(
        model=MODEL, max_tokens=1500, system=build_system_prompt(), messages=history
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
        st.selectbox("کلاس", CLASSES, key="cls")
        st.selectbox("مضمون", SUBJECTS, key="subject")
        st.selectbox("جواب کی زبان", ANSWER_LANGS, key="ans_lang")
        st.selectbox("Learning Mode", list(MODES), key="mode")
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
