import streamlit as st
from theme import setup_page, html
from ui_art import panel_title_html, empty_html, esc

user = setup_page("Job Prep", "💼", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to use Job Preparation.")
    if st.button("Go to Home / Sign In", key="job_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

user_id = user["id"]
username = esc(user.get("username", "Learner"))

html(panel_title_html(f"Job Preparation · {username}"))
st.caption("Practice interview questions, role-specific briefs, and technical checklists.")

st.session_state.setdefault("job_prep_items", [])

with st.form("job_prep_form"):
    role = st.text_input("Target role", placeholder="e.g., Python Backend Engineer, AI Engineer")
    company_notes = st.text_area(
        "Job description or key skills",
        placeholder="Paste requirements, stack details, or syllabus topics...",
        height=160,
    )
    level = st.selectbox("Experience level", ["Junior / Intern", "Mid-level", "Entry-level"])
    submitted = st.form_submit_button("Add Prep Brief", type="primary")

if submitted:
    if not role.strip():
        st.error("Enter a target role first.")
    else:
        st.session_state["job_prep_items"].append(
            {
                "user_id": user_id,
                "role": role.strip(),
                "level": level,
                "notes": company_notes.strip(),
            }
        )
        st.success("Saved to your current session.")

items = [x for x in st.session_state["job_prep_items"] if x.get("user_id") == user_id]
if not items:
    html(empty_html("No job prep briefs yet. Add a role above to start."))
else:
    for idx, item in enumerate(reversed(items), start=1):
        with st.expander(f"{idx}. {item['role']} ({item['level']})", expanded=(idx == 1)):
            st.write(item["notes"] or "No extra notes provided.")
