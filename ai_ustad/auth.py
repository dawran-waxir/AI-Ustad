import hashlib
import hmac
import json
import re
import secrets
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

import bcrypt
import streamlit as st

from config import APP_SECRET, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM
from database import get_db, utc_now, log_action

ROLES = ("learner", "reviewer", "admin", "super_admin")
MIN_PASSWORD = 10
COOKIE_NAME = "ai_ustad_remember"
REMEMBER_DAYS = 90
RESET_MINUTES = 15
RESET_MAX_ATTEMPTS = 5
RESET_MAX_PER_HOUR = 3
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ------------------------------------------------------------------ passwords / users
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_user(username, password, email="", role="learner"):
    username = username.strip()
    if len(username) < 3 or len(password) < MIN_PASSWORD:
        raise ValueError(f"Username must have at least 3 characters and password at least {MIN_PASSWORD}.")
    if role not in ROLES:
        raise ValueError("Invalid role.")
    with get_db() as conn:
        try:
            conn.execute(
                "INSERT INTO users(username,email,password_hash,role,created_at) VALUES (?,?,?,?,?)",
                (username, email.strip(), hash_password(password), role, utc_now())
            )
        except Exception as exc:
            if "UNIQUE" in str(exc).upper():
                raise ValueError("This username is already taken. Please choose another one.") from exc
            raise


def authenticate(username, password):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username=? AND is_active=1", (username.strip(),)
        ).fetchone()
    if row and verify_password(password, row["password_hash"]):
        return dict(row)
    return None


def set_password(user_id, new_password):
    """Store a new password and sign the user out everywhere (all remember-me tokens are deleted)."""
    if len(new_password) < MIN_PASSWORD:
        raise ValueError(f"Password must have at least {MIN_PASSWORD} characters.")
    with get_db() as conn:
        conn.execute("UPDATE users SET password_hash=? WHERE id=?", (hash_password(new_password), user_id))
        conn.execute("DELETE FROM remember_tokens WHERE user_id=?", (user_id,))


def change_password(user_id, current_password, new_password):
    with get_db() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id=?", (user_id,)).fetchone()
    if not row or not verify_password(current_password, row["password_hash"]):
        raise ValueError("Current password is incorrect.")
    set_password(user_id, new_password)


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


# ------------------------------------------------------------------ "stay signed in" (remember me)
# How it works:
#   * login  -> a random token is saved (hashed) in the database and a cookie is queued;
#   * the cookie is written by a tiny hidden script on the NEXT page render (flush_cookie_job);
#   * every new visit reads the cookie on the server (st.context.cookies, no flicker, no component
#     round-trip) and signs the user in again without asking for the password.
def _token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def issue_remember_token(user_id, days=REMEMBER_DAYS):
    token = secrets.token_urlsafe(40)
    expires = datetime.now(timezone.utc) + timedelta(days=days)
    with get_db() as conn:
        conn.execute("DELETE FROM remember_tokens WHERE expires_at<?", (utc_now(),))
        conn.execute("INSERT INTO remember_tokens(token_hash,user_id,expires_at,created_at) VALUES (?,?,?,?)",
                     (_token_hash(token), user_id, expires.isoformat(), utc_now()))
    return token


def user_for_token(token):
    if not token:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT u.* FROM remember_tokens t JOIN users u ON u.id=t.user_id "
            "WHERE t.token_hash=? AND t.expires_at>? AND u.is_active=1",
            (_token_hash(token), utc_now())).fetchone()
    return dict(row) if row else None


def revoke_token(token):
    if token:
        with get_db() as conn:
            conn.execute("DELETE FROM remember_tokens WHERE token_hash=?", (_token_hash(token),))


def _read_cookie():
    try:
        value = st.context.cookies.get(COOKIE_NAME)
    except Exception:
        return None
    return value if isinstance(value, str) and value else None


def remember_user(user, days=REMEMBER_DAYS):
    token = issue_remember_token(user["id"], days)
    st.session_state["_cookie_job"] = {"action": "set", "token": token, "days": days}


def flush_cookie_job():
    """Write/delete the remember cookie in the browser. Called on every page render."""
    job = st.session_state.pop("_cookie_job", None)
    if not job:
        return
    if job["action"] == "set":
        value, age = json.dumps(job["token"]), int(job["days"]) * 86400
    else:
        value, age = json.dumps(""), 0
    script = (
        "<script>(function(){var d=window.parent.document,p=window.parent.location.protocol;"
        f"d.cookie='{COOKIE_NAME}='+{value}+'; path=/; max-age={age}; SameSite=Lax'+(p==='https:'?'; Secure':'');"
        "})();</script>"
    )
    with st.container(key="cookie_writer"):
        if hasattr(st, "iframe"):            # newer Streamlit
            st.iframe(script, height=1, width=1)
        else:                                # older Streamlit (>=1.42)
            import streamlit.components.v1 as components
            components.html(script, height=1)


def restore_remembered_user():
    if current_user():
        return current_user()
    if st.session_state.get("_signed_out"):
        return None
    user = user_for_token(_read_cookie())
    if user:
        st.session_state.user = user
    return user


def start_session(user, remember=True):
    st.session_state.user = user
    st.session_state.pop("_signed_out", None)
    if remember:
        remember_user(user)


def sign_out():
    revoke_token(_read_cookie())
    st.session_state["_cookie_job"] = {"action": "clear"}
    st.session_state["_signed_out"] = True
    st.session_state.pop("user", None)
    st.session_state.pop("global_query", None)


# ------------------------------------------------------------------ forgot password (e-mail code)
def email_configured():
    return bool(SMTP_HOST and SMTP_USER and SMTP_PASSWORD)


def _send_email(to, subject, body):
    msg = EmailMessage()
    msg["From"] = SMTP_FROM or SMTP_USER
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    ctx = ssl.create_default_context()
    if SMTP_PORT == 465:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ctx, timeout=20) as smtp:
            smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as smtp:
            smtp.starttls(context=ctx)
            smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(msg)


def _code_hash(user_id, code):
    key = (APP_SECRET or "ai-ustad-change-me").encode("utf-8")
    return hmac.new(key, f"{user_id}:{code}".encode("utf-8"), hashlib.sha256).hexdigest()


def _find_user(identifier):
    identifier = (identifier or "").strip()
    if not identifier:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE is_active=1 AND (username=? OR lower(email)=lower(?)) "
            "ORDER BY (username=?) DESC LIMIT 1", (identifier, identifier, identifier)).fetchone()
    return dict(row) if row else None


def request_password_reset(identifier):
    """Send a 6-digit code to the account's e-mail. Returns 'sent', 'no_email_setup' or 'mail_error'.
    Unknown accounts also return 'sent' so the form does not reveal who is registered."""
    if not email_configured():
        return "no_email_setup"
    user = _find_user(identifier)
    if not user or not (user.get("email") or "").strip():
        return "sent"
    hour_ago = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    with get_db() as conn:
        recent = conn.execute("SELECT COUNT(*) FROM password_resets WHERE user_id=? AND created_at>?",
                              (user["id"], hour_ago)).fetchone()[0]
        if recent >= RESET_MAX_PER_HOUR:
            return "sent"
        conn.execute("UPDATE password_resets SET used=1 WHERE user_id=?", (user["id"],))
        code = f"{secrets.randbelow(1_000_000):06d}"
        expires = datetime.now(timezone.utc) + timedelta(minutes=RESET_MINUTES)
        conn.execute("INSERT INTO password_resets(user_id,code_hash,expires_at,created_at) VALUES (?,?,?,?)",
                     (user["id"], _code_hash(user["id"], code), expires.isoformat(), utc_now()))
    try:
        _send_email(
            user["email"], "AI Ustad password reset code",
            f"Assalam o Alaikum {user['username']},\n\nYour AI Ustad password reset code is: {code}\n\n"
            f"It works for {RESET_MINUTES} minutes. If you did not ask for this, ignore this e-mail.\n")
    except Exception as exc:  # network / wrong SMTP password etc.
        print(f"[AI Ustad] could not send reset e-mail: {exc}")
        return "mail_error"
    return "sent"


def reset_password_with_code(identifier, code, new_password):
    """Returns (ok, message)."""
    if len(new_password) < MIN_PASSWORD:
        return False, f"Password must have at least {MIN_PASSWORD} characters."
    user = _find_user(identifier)
    code = (code or "").strip()
    bad = (False, "The code is wrong or has expired. Ask for a new code.")
    if not user or not code:
        return bad
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM password_resets WHERE user_id=? AND used=0 AND expires_at>? "
            "ORDER BY id DESC LIMIT 1", (user["id"], utc_now())).fetchone()
        if not row or row["attempts"] >= RESET_MAX_ATTEMPTS:
            return bad
        conn.execute("UPDATE password_resets SET attempts=attempts+1 WHERE id=?", (row["id"],))
        if not hmac.compare_digest(row["code_hash"], _code_hash(user["id"], code)):
            return bad
        conn.execute("UPDATE password_resets SET used=1 WHERE id=?", (row["id"],))
    set_password(user["id"], new_password)
    log_action(user["id"], "password_reset", user["username"], "via e-mail code")
    return True, "Password changed. You can sign in with your new password."
