import bcrypt
import streamlit as st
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
