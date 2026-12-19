import streamlit as st
from auth import require_login
from database import get_db
from ai_service import chat

st.set_page_config(page_title="Job Preparation", page_icon="🎯", layout="wide")
from ui_theme import apply_theme
apply_theme()
user = require_login()
st.title("Government Job Preparation")

with get_db() as conn:
    categories = conn.execute("SELECT * FROM job_categories WHERE active=1 ORDER BY name").fetchall()
    orgs = conn.execute("SELECT * FROM organisations WHERE active=1 ORDER BY name").fetchall()

if not categories:
    st.info("No job categories are configured yet. Ask an administrator to add catalogue records.")
    st.stop()

category_map = {r["name"]: r["id"] for r in categories}
category_name = st.selectbox("1. Select job category", list(category_map))
org_map = {r["name"]: r["id"] for r in orgs}
org_name = st.selectbox("2. Recruiting organisation", ["Any / not selected"] + list(org_map))
with get_db() as conn:
    query = "SELECT * FROM job_posts WHERE active=1 AND category_id=?"
    params = [category_map[category_name]]
    if org_name != "Any / not selected":
        query += " AND organisation_id=?"
        params.append(org_map[org_name])
    posts = conn.execute(query + " ORDER BY title", params).fetchall()

if posts:
    post_map = {r["title"]: r["id"] for r in posts}
    post_title = st.selectbox("3. Select post", list(post_map))
    with get_db() as conn:
        syllabi = conn.execute("SELECT * FROM syllabi WHERE post_id=? AND active=1", (post_map[post_title],)).fetchall()
    if syllabi:
        syllabus_map = {f"{s['title']} · {s['verification_status']}": s["id"] for s in syllabi}
        syllabus_label = st.selectbox("4. Select syllabus", list(syllabus_map))
        syllabus_id = syllabus_map[syllabus_label]
        with get_db() as conn:
            subjects = conn.execute("SELECT * FROM subjects WHERE syllabus_id=? ORDER BY sort_order,title", (syllabus_id,)).fetchall()
        if subjects:
            subject_map = {s["title"]: s["id"] for s in subjects}
            subject_title = st.selectbox("5. Subject", list(subject_map))
            with get_db() as conn:
                chapters = conn.execute("SELECT * FROM chapters WHERE subject_id=? ORDER BY sort_order,title", (subject_map[subject_title],)).fetchall()
            if chapters:
                chapter_map = {c["title"]: c["id"] for c in chapters}
                chapter_title = st.selectbox("6. Chapter", list(chapter_map))
                with get_db() as conn:
                    topics = conn.execute("SELECT * FROM topics WHERE chapter_id=? ORDER BY sort_order,title", (chapter_map[chapter_title],)).fetchall()
                if topics:
                    st.markdown("**Topics**")
                    for t in topics:
                        st.write("•", t["title"])
                else:
                    st.info("No topics have been added to this chapter yet.")
            else:
                st.info("No chapters have been added to this subject yet.")
        else:
            st.info("No subjects have been added to this syllabus yet.")
    else:
        st.warning("No syllabus is configured for this post. Use general preparation or ask an administrator to add a sourced syllabus.")
else:
    st.warning("No configured posts were found for this category and organisation. The category is available, but a post-specific syllabus has not been added.")

st.divider()
st.subheader("General topic explainer")
topic = st.text_input("Enter a topic to understand")
language = st.selectbox("Explanation language", ["English", "Urdu", "Pashto"])
if st.button("Explain topic", disabled=not topic.strip()):
    try:
        answer = chat("You are a careful exam-preparation tutor. Explain accurately and simply. State uncertainty. Respond in " + language + ".",
                      "Explain this topic for a Pakistani government recruitment-test candidate: " + topic,
                      max_tokens=1600)
        st.markdown(answer)
    except Exception as exc:
        st.error(str(exc))
