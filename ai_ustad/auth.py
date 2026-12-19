import sqlite3
import bcrypt
import streamlit as st
from database import get_db, utc_now

# "learner" and "reviewer" are kept so existing accounts keep working.
ROLES = (
    "student",
    "teacher",
    "candidate",
    "learner",
    "reviewer",
    "admin",
    "super_admin",
)
# Roles that anyone may pick when registering themselves. Never admin roles.
SELF_REGISTER_ROLES = ("student", "teacher", "candidate")
# Public-facing categories that count as the old "learner" role, so pages that
# still say require_roles("learner", ...) keep working for them.
LEARNER_LIKE_ROLES = ("student", "teacher", "candidate")
MIN_PASSWORD_LEN = 10


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    if not password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def create_user(
    username: str,
    password: str,
    email: str = "",
    role: str = "learner",
    preferred_language: str = "English",
):
    clean_username = (username or "").strip()
    clean_email = (email or "").strip()
    clean_lang = (
        preferred_language
        if preferred_language in ("English", "Urdu", "Pashto")
        else "English"
    )

    if len(clean_username) < 3:
        raise ValueError("Username must have at least 3 characters.")
    if not password or len(password) < MIN_PASSWORD_LEN:
        raise ValueError(
            f"Password must have at least {MIN_PASSWORD_LEN} characters."
        )
    if role not in ROLES:
        raise ValueError("Invalid role.")

    password_hash = hash_password(password)

    try:
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO users(
                    username, email, password_hash, role, preferred_language, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_username,
                    clean_email,
                    password_hash,
                    role,
                    clean_lang,
                    utc_now(),
                ),
            )
    except sqlite3.IntegrityError as exc:
        # Only a duplicate username/email should read as "already taken".
        if "UNIQUE" in str(exc).upper():
            raise ValueError("That username is already taken.") from exc
        raise ValueError(f"Could not create the account: {exc}") from exc


def authenticate(username: str, password: str):
    clean_username = (username or "").strip()
    if not clean_username or not password:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username=? AND is_active=1",
            (clean_username,),
        ).fetchone()
    if row and verify_password(password, row["password_hash"]):
        return dict(row)
    return None


def bootstrap_admin(username: str, password: str, email: str):
    if not username or not password:
        return
    with get_db() as conn:
        exists = conn.execute(
            "SELECT id FROM users WHERE role='super_admin' LIMIT 1"
        ).fetchone()
    if not exists:
        try:
            create_user(username, password, email, "super_admin")
        except Exception:
            # Do not crash startup; admin can still be created per setup docs.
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
    allowed = set(roles)
    # A student/teacher/candidate passes any check that allows "learner".
    if "learner" in allowed:
        allowed.update(LEARNER_LIKE_ROLES)
    if user["role"] not in allowed:
        st.error("You do not have permission to access this page.")
        st.stop()
    return user
