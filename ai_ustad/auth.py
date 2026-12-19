import hashlib
import secrets
from datetime import datetime, timedelta, timezone
import bcrypt
import streamlit as st
from database import get_db, utc_now

ROLES = ("learner", "reviewer", "admin", "super_admin")
REMEMBER_DAYS = 14


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_remember_token(user_id: int, days: int = REMEMBER_DAYS) -> str:
    raw_token = secrets.token_urlsafe(32)
    expires_at = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO user_sessions(token_hash, user_id, expires_at, created_at) VALUES (?,?,?,?)",
            (_hash_token(raw_token), user_id, expires_at, utc_now()),
        )
    return raw_token


def restore_remembered_user():
    if st.session_state.get("user"):
        return st.session_state["user"]
    token = st.query_params.get("auth_token")
    if not token:
        return None
    token_hash = _hash_token(str(token))
    now = utc_now()
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT u.*
            FROM user_sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ? AND s.expires_at > ? AND u.is_active = 1
            """,
            (token_hash, now),
        ).fetchone()
    if row:
        user = dict(row)
        st.session_state["user"] = user
        return user
    return None


def clear_remember_token():
    token = st.query_params.get("auth_token")
    if token:
        with get_db() as conn:
            conn.execute("DELETE FROM user_sessions WHERE token_hash = ?", (_hash_token(str(token)),))
        try:
            del st.query_params["auth_token"]
        except Exception:
            pass
