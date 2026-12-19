import streamlit as st
from auth import require_login
from database import get_db
from quiz_service import get_attempt_history

st.set_page_config(page_title="My Progress", page_icon="📈", layout="wide")
from ui_theme import apply_theme
apply_theme()
user = require_login()
st.title("My Learning Progress")

attempts = get_attempt_history(user["id"])
if not attempts:
    st.info("Complete a quiz to see your progress here.")
else:
    total_attempts = len(attempts)
    average = sum(a["percentage"] for a in attempts) / total_attempts
    best = max(a["percentage"] for a in attempts)
    c1,c2,c3 = st.columns(3)
    c1.metric("Quiz attempts", total_attempts)
    c2.metric("Average score", f"{average:.1f}%")
    c3.metric("Best score", f"{best:.1f}%")
    st.subheader("Attempt history")
    st.dataframe([{
        "Quiz": a["quiz_title"], "Score": f"{a['score']}/{a['total']}",
        "Percentage": f"{a['percentage']:.1f}%", "Submitted": a["submitted_at"]
    } for a in attempts], use_container_width=True)
    weak = [a["quiz_title"] for a in attempts if a["percentage"] < 60]
    if weak:
        st.warning("Consider revising the topics covered by these lower-scoring quizzes: " + ", ".join(weak))
