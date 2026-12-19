"""Streamlit-free checks for the dashboard data helpers and HTML builders.
Run: python tests_design.py"""
import os
import tempfile
from datetime import datetime, timedelta, timezone

os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["UPLOAD_DIR"] = os.path.join(tempfile.mkdtemp(), "up")
os.environ["RESOURCE_DIR"] = os.path.join(tempfile.mkdtemp(), "res")

from database import init_db, get_db
from dashboard_service import recent_activities, weekly_progress, global_search, time_ago
from ui_art import progress_html, activity_row_html, hero_html, ring_uri, compact


def main():
    init_db()
    now = datetime.now(timezone.utc)
    iso = lambda dt: dt.isoformat()
    with get_db() as c:
        c.execute("INSERT INTO users(id,username,password_hash,created_at) VALUES (1,'u','x',?)", (iso(now),))
        c.execute("INSERT INTO documents(owner_id,title,file_path,page_count,created_at) VALUES (1,'ML Basics','/x',12,?)", (iso(now - timedelta(hours=2)),))
        c.execute("INSERT INTO quizzes(id,owner_id,title,created_at) VALUES (1,1,'FPSC 100%_test',?)", (iso(now),))
        c.execute("INSERT INTO quiz_attempts(quiz_id,user_id,score,total,percentage,started_at,submitted_at) VALUES (1,1,8,10,80,?,?)", (iso(now), iso(now - timedelta(minutes=5))))
        c.execute("INSERT INTO quiz_attempts(quiz_id,user_id,score,total,percentage,started_at,submitted_at) VALUES (1,1,6,10,60,?,?)", (iso(now), iso(now - timedelta(days=2))))
        c.execute("INSERT INTO resources(title,resource_type,agency,review_status,visibility,created_at,updated_at) VALUES ('ETEA Paper','Past paper','ETEA','Published','Public',?,?)", (iso(now), iso(now)))

    acts = recent_activities(1, 4)
    assert [a["kind"] for a in acts] == ["quiz", "document", "quiz"], acts   # newest first
    assert acts[1]["title"] == "ML Basics.pdf"

    prog = weekly_progress(1)
    assert len(prog["bars"]) == 7 and prog["attempts"] == 2
    assert abs(prog["overall"] - 70) < 1e-9
    assert prog["bars"][-1][1] == 80 and prog["bars"][-3][1] == 60

    assert weekly_progress(999)["overall"] is None
    assert time_ago(iso(now - timedelta(hours=2))) == "2h ago"
    assert time_ago(iso(now)) == "just now"

    assert {h["kind"] for h in global_search(1, "etea")} == {"Library"}
    assert global_search(1, "100%")[0]["kind"] == "Quiz"   # % is escaped, not a wildcard
    assert global_search(1, "%") == [] and global_search(1, "a") == []
    assert global_search(2, "ML") == []                    # other learners' PDFs stay private

    assert "Dost <b>" not in activity_row_html("document", "Dost <b>", "x")  # HTML is escaped
    assert "\n" not in compact(hero_html())
    assert ring_uri(None).startswith("data:image/svg+xml;base64,")
    assert progress_html(70, prog["bars"]).count('class="au-bar"') == 7
    print("Design checks passed.")


if __name__ == "__main__":
    main()
