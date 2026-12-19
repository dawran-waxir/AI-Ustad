"""Read-only data helpers for the dashboard. No Streamlit imports, so they are easy to test."""
from datetime import datetime, timedelta, timezone
from database import get_db


def _parse(iso):
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def time_ago(iso, now=None):
    dt = _parse(iso)
    if dt is None:
        return ""
    now = now or datetime.now(timezone.utc)
    seconds = max(0, int((now - dt).total_seconds()))
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    if seconds < 30 * 86400:
        return f"{seconds // 86400}d ago"
    return dt.strftime("%d %b %Y")


def recent_activities(user_id, limit=4):
    """Latest uploads and quiz attempts for one learner, newest first."""
    with get_db() as conn:
        docs = conn.execute(
            "SELECT title, page_count, created_at FROM documents WHERE owner_id=? ORDER BY id DESC LIMIT ?",
            (user_id, limit)).fetchall()
        attempts = conn.execute(
            """SELECT q.title, a.score, a.total, a.percentage, a.submitted_at, a.started_at
               FROM quiz_attempts a JOIN quizzes q ON q.id=a.quiz_id
               WHERE a.user_id=? ORDER BY a.id DESC LIMIT ?""", (user_id, limit)).fetchall()
    items = []
    for d in docs:
        name = d["title"] if d["title"].lower().endswith(".pdf") else d["title"] + ".pdf"
        items.append({"kind": "document", "title": name,
                      "detail": f"Indexed · {d['page_count']} pages",
                      "when": d["created_at"], "page": "pages/2_PDF_Tutor.py"})
    for a in attempts:
        items.append({"kind": "quiz", "title": a["title"],
                      "detail": f"Quiz · {a['score']}/{a['total']} ({a['percentage']:.0f}%)",
                      "when": a["submitted_at"] or a["started_at"], "page": "pages/6_My_Progress.py"})
    floor = datetime.min.replace(tzinfo=timezone.utc)
    items.sort(key=lambda x: _parse(x["when"]) or floor, reverse=True)
    return items[:limit]


def weekly_progress(user_id, days=7, today=None):
    """Average quiz score per day for the last `days` days plus the overall average."""
    today = (today or datetime.now(timezone.utc)).date()
    start = today - timedelta(days=days - 1)
    with get_db() as conn:
        rows = conn.execute(
            "SELECT percentage, submitted_at FROM quiz_attempts WHERE user_id=? AND submitted_at IS NOT NULL",
            (user_id,)).fetchall()
    per_day = {}
    for r in rows:
        dt = _parse(r["submitted_at"])
        if dt and start <= dt.date() <= today:
            per_day.setdefault(dt.date(), []).append(r["percentage"])
    bars = []
    for i in range(days):
        day = start + timedelta(days=i)
        vals = per_day.get(day)
        bars.append((day.strftime("%a"), sum(vals) / len(vals) if vals else None))
    overall = sum(r["percentage"] for r in rows) / len(rows) if rows else None
    return {"bars": bars, "overall": overall, "attempts": len(rows)}


def _like(text):
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def global_search(user_id, text, limit=12):
    """Search published resources, job posts and the learner's own documents and quizzes."""
    text = (text or "").strip()
    if len(text) < 2:
        return []
    pat = _like(text)
    results = []
    with get_db() as conn:
        for r in conn.execute(
            """SELECT title, resource_type, agency FROM resources
               WHERE review_status='Published' AND visibility='Public'
               AND (title LIKE ? ESCAPE '\\' OR description LIKE ? ESCAPE '\\' OR agency LIKE ? ESCAPE '\\'
                    OR subject LIKE ? ESCAPE '\\') LIMIT ?""", (pat, pat, pat, pat, limit)):
            results.append({"kind": "Library", "title": r["title"],
                            "detail": " · ".join(x for x in (r["resource_type"], r["agency"]) if x),
                            "page": "pages/4_Resource_Library.py"})
        for r in conn.execute(
            "SELECT title FROM job_posts WHERE active=1 AND title LIKE ? ESCAPE '\\' LIMIT ?", (pat, limit)):
            results.append({"kind": "Job post", "title": r["title"], "detail": "Government-job preparation",
                            "page": "pages/1_Job_Preparation.py"})
        for r in conn.execute(
            "SELECT title, page_count FROM documents WHERE owner_id=? AND title LIKE ? ESCAPE '\\' LIMIT ?",
            (user_id, pat, limit)):
            results.append({"kind": "My PDF", "title": r["title"], "detail": f"{r['page_count']} pages",
                            "page": "pages/2_PDF_Tutor.py"})
        for r in conn.execute(
            "SELECT title FROM quizzes WHERE owner_id=? AND title LIKE ? ESCAPE '\\' LIMIT ?",
            (user_id, pat, limit)):
            results.append({"kind": "Quiz", "title": r["title"], "detail": "Saved quiz",
                            "page": "pages/3_Quiz_Center.py"})
    return results[:limit]
