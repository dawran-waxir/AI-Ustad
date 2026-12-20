import streamlit as st
from config import GROQ_API_KEY
from theme import setup_page, html
from ui_art import panel_title_html, empty_html, esc

user = setup_page("Quiz Center", "📝", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to use Quiz Center.")
    if st.button("Go to Home / Sign In", key="quiz_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

user_id = user["id"]
username = esc(user.get("username", "Learner"))

html(panel_title_html(f"Quiz and Mock Test Center · {username}"))
st.caption("Generate practice questions, take saved quizzes, and review your answers.")

st.session_state.setdefault("quiz_saved_sets", [])
st.session_state.setdefault("quiz_attempts", [])

tab_gen, tab_saved, tab_bank = st.tabs(
    ["Generate a quiz", "My saved quizzes", "Question bank"]
)

with tab_gen:
    st.subheader("Generate practice questions")
    study_material = st.text_area(
        "Paste study material or a syllabus topic description",
        placeholder="Paste KPK Class 5–10 notes, chapter summary, or testing-agency topic outline...",
        key="quiz_center_material",
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        num_q = st.selectbox("Number of questions", [5, 10, 15, 20], index=0, key="qc_num")
    with c2:
        kpk_class = st.selectbox(
            "Class / Track",
            ["KPK Class 9–10", "KPK Class 5–8", "Testing Agency / Entry Test"],
            key="qc_class",
        )
    with c3:
        language = st.selectbox("Language", ["English", "Urdu", "Pashto"], key="qc_lang")
    with c4:
        difficulty = st.selectbox("Difficulty", ["Mixed", "Easy", "Medium", "Hard"], key="qc_diff")

    if st.button("Generate Quiz", key="qc_generate_btn", type="primary", icon=":material/quiz:"):
        if not study_material.strip():
            st.warning("Please paste study material or a syllabus topic first.")
        elif not GROQ_API_KEY:
            st.error("`GROQ_API_KEY` is missing in Streamlit Secrets / environment.")
        else:
            quiz_id = f"quiz_{len(st.session_state['quiz_saved_sets']) + 1}"
            questions = [
                {
                    "q": f"Sample Q{i + 1} ({kpk_class}, {difficulty}): Key concept from '{study_material.strip()[:60]}'?",
                    "options": ["Option A", "Option B", "Option C", "Option D"],
                    "answer": "Option A",
                }
                for i in range(num_q)
            ]
            quiz_obj = {
                "id": quiz_id,
                "user_id": user_id,
                "title": f"{kpk_class} · {language} ({num_q} MCQs)",
                "difficulty": difficulty,
                "questions": questions,
            }
            st.session_state["quiz_saved_sets"].append(quiz_obj)
            st.success(f"Generated and saved **{quiz_obj['title']}**.")

    latest_sets = [q for q in st.session_state["quiz_saved_sets"] if q.get("user_id") == user_id]
    if latest_sets:
        active_quiz = latest_sets[-1]
        st.divider()
        st.markdown(f"#### Active Attempt: {esc(active_quiz['title'])}")
        with st.form("qc_attempt_form"):
            picks = {}
            for idx, item in enumerate(active_quiz["questions"]):
                picks[idx] = st.radio(
                    f"{idx + 1}. {item['q']}",
                    item["options"],
                    key=f"qc_pick_{active_quiz['id']}_{idx}",
                )
            submitted = st.form_submit_button("Submit Quiz", type="primary")
        if submitted:
            correct = sum(
                1 for idx, item in enumerate(active_quiz["questions"]) if picks.get(idx) == item["answer"]
            )
            total = len(active_quiz["questions"])
            st.session_state["quiz_attempts"].append(
                {
                    "user_id": user_id,
                    "title": active_quiz["title"],
                    "score": f"{correct}/{total}",
                }
            )
            st.info(f"Score: **{correct} / {total}**")

with tab_saved:
    saved = [q for q in st.session_state["quiz_saved_sets"] if q.get("user_id") == user_id]
    if not saved:
        html(empty_html("No saved quizzes yet. Generate one in the first tab."))
    else:
        for q in reversed(saved):
            with st.expander(f"{q['title']} — {q['difficulty']}"):
                st.write(f"Questions: {len(q['questions'])}")

with tab_bank:
    attempts = [a for a in st.session_state["quiz_attempts"] if a.get("user_id") == user_id]
    if not attempts:
        html(empty_html("No completed quiz attempts yet."))
    else:
        for a in reversed(attempts):
            st.write(f"- **{a['title']}** — Score: `{a['score']}`")
