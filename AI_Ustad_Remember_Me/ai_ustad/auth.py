import bcrypt
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
import streamlit as st
import extra_streamlit_components as stx
from database import get_db, utc_now

ROLES = ("learner", "reviewer", "admin", "super_admin")

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False

def create_user(username, password, email="", role="learner"):
    username = username.strip()
    if len(username) < 3 or len(password) < 10:
        raise ValueError("Username must have at least 3 characters and password at least 10.")
    if role not in ROLES:
        raise ValueError("Invalid role.")
    with get_db() as conn:
        conn.execute(
            "INSERT INTO users(username,email,password_hash,role,created_at) VALUES (?,?,?,?,?)",
            (username, email.strip(), hash_password(password), role, utc_now())
        )

def authenticate(username, password):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username=? AND is_active=1", (username.strip(),)
        ).fetchone()
    if row and verify_password(password, row["password_hash"]):
        return dict(row)
    return None

def bootstrap_admin(username, password, email):
    if not username or not password:
        return
    with get_db() as conn:
        exists = conn.execute("SELECT id FROM users WHERE role='super_admin' LIMIT 1").fetchone()
    if not exists:
        try:
            create_user(username, password, email, "super_admin")
        except Exception:
            # Do not crash startup; the administrator can be created from the setup instructions.
            pass

def current_user():
    return st.session_state.get("user")

def require_login():
    user = current_user()
    if not user:
        st.warning("Please sign in from the Home page.")
        st.stop()
    return user

def require_roles(*roles):
    user = require_login()
    if user["role"] not in roles:
        st.error("You do not have permission to access this page.")
        st.stop()
    return user


_cookie_manager = None
def cookie_manager():
    global _cookie_manager
    if _cookie_manager is None:
        _cookie_manager = stx.CookieManager(key="ai_ustad_cookie_manager")
    return _cookie_manager

def _token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def remember_user(user, days=30):
    token = secrets.token_urlsafe(40)
    expires = datetime.now(timezone.utc) + timedelta(days=days)
    with get_db() as conn:
        conn.execute("INSERT INTO remember_tokens(token_hash,user_id,expires_at,created_at) VALUES (?,?,?,?)",
                     (_token_hash(token), user["id"], expires.isoformat(), utc_now()))
    cookie_manager().set("ai_ustad_remember", token, expires_at=expires, key="remember_cookie_set")

def restore_remembered_user():
    if current_user():
        return current_user()
    token = cookie_manager().get("ai_ustad_remember")
    if not token:
        return None
    with get_db() as conn:
        row = conn.execute("SELECT u.* FROM remember_tokens t JOIN users u ON u.id=t.user_id WHERE t.token_hash=? AND t.expires_at>? AND u.is_active=1",
                           (_token_hash(token), utc_now())).fetchone()
    if row:
        st.session_state.user = dict(row)
        return st.session_state.user
    return None

def sign_out():
    token = cookie_manager().get("ai_ustad_remember")
    if token:
        with get_db() as conn:
            conn.execute("DELETE FROM remember_tokens WHERE token_hash=?", (_token_hash(token),))
        cookie_manager().delete("ai_ustad_remember", key="remember_cookie_delete")
    st.session_state.pop("user", None)
    st.session_state.pop("global_query", None)
