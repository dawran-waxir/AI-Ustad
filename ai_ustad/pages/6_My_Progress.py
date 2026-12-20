import streamlit as st
from theme import setup_page, html
from ui_art import panel_title_html, empty_html, progress_html, esc

user = setup_page("My Progress", "📈", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to view your progress.")
    if st.button("Go to Home / Sign In", key="prog_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

user_id = user["id"]
username = esc(user.get("username", "Learner"))

html(panel_title_html(f"My Progress & Analytics · {username}"))
st.caption("Track your quiz scores, study consistency, and subject readiness.")

attempts = [
    a for a in st.session_state.get("quiz_attempts", [])
    if a.get("user_id") == user_id
]
saved_quizzes = [
    q for q in st.session_state.get("quiz_saved_sets", [])
    if q.get("user_id") == user_id
]
resources = [
    r for r in st.session_state.get("resources_library", [])
    if r.get("user_id") == user_id
]


def parse_score_pct(score_str):
    try:
        got, total = str(score_str).split("/")
        total_i = int(total.strip())
        if total_i <= 0:
            return 0
        return round((int(got.strip()) / total_i) * 100)
    except Exception:
        return 0


recent_attempts = attempts[-7:]
percentages = [parse_score_pct(a.get("score", "0/1")) for a in recent_attempts]
avg_score = round(sum(percentages) / len(percentages)) if percentages else 0

m1, m2, m3 = st.columns(3)
m1.metric("Completed Quizzes", len(attempts))
m2.metric("Average Score", f"{avg_score}%" if attempts else "—")
m3.metric("Saved Resources", len(resources))

st.write("")

# Build (label, value) pairs expected by ui_art.progress_html
bars = []
missing = 7 - len(recent_attempts)
for i in range(missing):
    bars.append((f"#{i + 1}", 0))
for idx, a in enumerate(recent_attempts, start=missing + 1):
    label = str(a.get("title", f"Q{idx}"))[:8]
    bars.append((label, parse_score_pct(a.get("score", "0/1"))))

with st.container(key="panel_my_progress"):
    html(panel_title_html("Recent Score Trend"))
    try:
        html(progress_html(avg_score, bars))
    except Exception:
        st.progress(max(0, min(100, avg_score)) / 100)
        for label, val in bars:
            st.caption(f"{esc(label)}: {val}%")
    if not attempts:
        st.caption("Complete a quiz in Quiz Center and your score trend will appear here.")
    else:
        st.caption(
            f"Showing last {len(recent_attempts)} attempt(s) out of {len(attempts)} total."
        )

st.write("")
st.subheader("Attempt History")
if not attempts:
    html(empty_html("No completed quiz attempts yet."))
else:
    for idx, a in enumerate(reversed(attempts), start=1):
        pct = parse_score_pct(a.get("score", "0/1"))
        title_safe = esc(a.get("title", "Quiz"))
        score_text = a.get("score", "0/0")
        st.write(f"**{idx}. {title_safe}** — `{score_text}` ({pct}%)")

if saved_quizzes:
    st.caption(f"You also have {len(saved_quizzes)} saved quiz set(s) ready to practice.")
