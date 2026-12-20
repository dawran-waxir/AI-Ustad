"""Auth checks (no browser needed). Run: python tests_auth.py"""
import os, tempfile
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
import auth
from database import init_db, get_db

def main():
    init_db()
    auth.create_user("alice", "first-password-1", "alice@example.com")
    try:
        auth.create_user("alice", "another-pass-12", "x@example.com"); raise SystemExit("duplicate allowed")
    except ValueError as e:
        assert "already taken" in str(e)
    uid = auth.authenticate("alice", "first-password-1")["id"]

    # remember-me token
    tok = auth.issue_remember_token(uid)
    assert auth.user_for_token(tok)["username"] == "alice"
    assert auth.user_for_token("bogus") is None
    auth.revoke_token(tok); assert auth.user_for_token(tok) is None

    # forgot password
    sent = {}
    auth.email_configured = lambda: True
    auth._send_email = lambda to, subj, body: sent.update(to=to, body=body)
    assert auth.request_password_reset("alice") == "sent"
    code = sent["body"].split("code is: ")[1][:6]
    assert sent["to"] == "alice@example.com"
    tok2 = auth.issue_remember_token(uid)
    assert not auth.reset_password_with_code("alice", "000000" if code != "000000" else "111111", "new-password-123")[0]
    assert not auth.reset_password_with_code("alice", code, "short")[0]
    ok, _ = auth.reset_password_with_code("alice@example.com", code, "new-password-123")
    assert ok and auth.authenticate("alice", "new-password-123")
    assert auth.authenticate("alice", "first-password-1") is None
    assert auth.user_for_token(tok2) is None            # old sessions are logged out
    assert not auth.reset_password_with_code("alice", code, "again-password-1")[0]   # code is single-use
    assert auth.request_password_reset("nobody") == "sent"   # no account leak
    for _ in range(6): auth.request_password_reset("alice")
    with get_db() as c:
        assert c.execute("SELECT COUNT(*) FROM password_resets").fetchone()[0] <= 3   # rate limit
    # change password
    auth.change_password(uid, "new-password-123", "third-password-12")
    try:
        auth.change_password(uid, "wrong", "fourth-password-1"); raise SystemExit("bad current accepted")
    except ValueError: pass
    print("Auth checks passed.")

if __name__ == "__main__":
    main()
