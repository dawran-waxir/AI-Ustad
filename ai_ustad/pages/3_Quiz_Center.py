import random
import streamlit as st
from auth import require_login
from database import get_db
from ai_service import generate_mcqs
from quiz_service import save_questions, create_quiz, get_user_quizzes, get_quiz_questions, submit_attempt

st.set_page_config(page_title="Quiz Center", page_icon="📝", layout="wide")
from ui_theme import apply_theme
apply_theme()
user = require_login()
st.title("Quiz and Mock Test Center")

tab1, tab2, tab3 = st.tabs(["Generate a quiz", "My saved quizzes", "Question bank"])

with tab1:
    st.subheader("Generate practice questions")
    source = st.text_area("Paste study material or a syllabus topic description", height=180)
    c1,c2,c3 = st.columns(3)
    with c1: count = st.selectbox("Number of questions", [5,10,15,20,30,50])
    with c2: language = st.selectbox("Language", ["English","Urdu","Pashto"])
    with c3: difficulty = st.selectbox("Difficulty", ["Mixed","Easy","Medium","Hard"])
    title = st.text_input("Quiz title", "My practice quiz")
    mode = st.selectbox("Mode", ["Practice","Mock"])
    timer = st.number_input("Time limit in minutes (0 = untimed)", min_value=0, max_value=240, value=0)
    if st.button("Generate and save quiz", disabled=not source.strip()):
        try:
            with st.spinner("Generating and checking questions..."):
                questions = generate_mcqs(source, count, language, difficulty)
            if not questions:
                st.warning("The source did not support valid questions. Try clearer or more detailed material.")
            else:
                ids = save_questions(user["id"], questions, language)
                quiz_id = create_quiz(user["id"], title, ids, language, mode, timer)
                st.success(f"Saved {len(ids)} questions in quiz #{quiz_id}.")
                st.info("AI-generated questions are practice material, not official or guaranteed exam questions.")
        except Exception as exc:
            st.error(str(exc))

with tab2:
    quizzes = get_user_quizzes(user["id"])
    if not quizzes:
        st.info("No saved quizzes yet.")
    else:
        qmap = {f"{q['title']} · #{q['id']}": q["id"] for q in quizzes}
        selected = st.selectbox("Choose a saved quiz", list(qmap))
        quiz_id = qmap[selected]
        questions = get_quiz_questions(quiz_id)
        st.write(f"{len(questions)} questions")
        if questions:
            with st.form(f"attempt_{quiz_id}"):
                answers = {}
                for i,q in enumerate(questions,1):
                    st.markdown(f"**Q{i}. {q['stem']}**")
                    answers[str(q["id"])] = st.radio(
                        "Choose one answer", ["A","B","C","D"], key=f"ans_{quiz_id}_{q['id']}",
                        format_func=lambda x, q=q: f"{x}. {q['option_'+x.lower()]}"
                    )
                submitted = st.form_submit_button("Submit answers")
            if submitted:
                result = submit_attempt(user["id"], quiz_id, answers)
                st.success(f"Result: {result['score']} / {result['total']} ({result['percentage']:.1f}%)")
                with st.expander("Review answers and explanations", expanded=True):
                    for i,q in enumerate(questions,1):
                        selected_answer = answers[str(q["id"])]
                        correct = selected_answer == q["correct_answer"]
                        st.markdown(f"**Q{i}: {'Correct' if correct else 'Incorrect'}**")
                        st.write(f"Your answer: {selected_answer} · Correct answer: {q['correct_answer']}")
                        st.write(q["explanation"] or "No explanation was provided.")
        if st.button("Shuffle question order"):
            st.info("For a new random order, reopen the quiz. Question order is currently stored as created.")

with tab3:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM questions WHERE created_by=? ORDER BY id DESC LIMIT 200", (user["id"],)).fetchall()
    st.write(f"Your saved questions: {len(rows)}")
    for q in rows:
        with st.expander(q["stem"]):
            st.write(f"A. {q['option_a']}")
            st.write(f"B. {q['option_b']}")
            st.write(f"C. {q['option_c']}")
            st.write(f"D. {q['option_d']}")
            st.caption(f"Answer: {q['correct_answer']} · {q['source_type']} · {q['difficulty']}")
