import streamlit as st
from theme import setup_page, html
from ui_art import panel_title_html, empty_html, esc

user = setup_page("Admin Panel", "🛡️", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to access the Admin Panel.")
    if st.button("Go to Home / Sign In", key="admin_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

role = str(user.get("role", "")).lower()
is_admin = bool(user.get("is_admin")) or role in {"admin", "superadmin"}
if not is_admin:
    st.error("Admin permission required to view this page.")
    st.stop()

admin_id = user["id"]
admin_name = esc(user.get("username", "Admin"))

html(panel_title_html(f"Admin Panel · {admin_name}"))
st.caption("Manage KPK classes/boards, review MCQs, inspect session activity, and monitor DB health.")

st.session_state.setdefault("admin_mcq_queue", [
    {
        "id": "mcq_101",
        "board": "BISE Peshawar (KPK)",
        "class_level": "Class 10",
        "question": "Which OSI layer handles routing between networks?",
        "status": "Pending Review",
    },
    {
        "id": "mcq_102",
        "board": "KPK Testing Agency",
        "class_level": "Class 9",
        "question": "What is the time complexity of binary search on a sorted array?",
        "status": "Pending Review",
    },
])
st.session_state.setdefault("admin_audit_logs", [])

tab_mcq, tab_kpk, tab_db = st.tabs(["MCQ Review", "KPK Class & Board", "DB & Audit Status"])

with tab_mcq:
    st.subheader("Pending MCQ Queue")
    queue = st.session_state["admin_mcq_queue"]
    if not queue:
        html(empty_html("No MCQs waiting for review."))
    else:
        for item in queue:
            with st.expander(f"[{item['status']}] {item['class_level']} · {item['board']} — {item['id']}"):
                st.write(item["question"])
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("Approve", key=f"approve_{item['id']}", type="primary"):
                        item["status"] = "Approved"
                        st.session_state["admin_audit_logs"].append(
                            f"Admin {admin_name} (id={admin_id}) approved {item['id']}"
                        )
                        st.rerun()
                with c2:
                    if st.button("Reject", key=f"reject_{item['id']}"):
                        item["status"] = "Rejected"
                        st.session_state["admin_audit_logs"].append(
                            f"Admin {admin_name} (id={admin_id}) rejected {item['id']}"
                        )
                        st.rerun()

with tab_kpk:
    st.subheader("KPK Class & Board Metadata")
    with st.form("kpk_metadata_form"):
        board_name = st.selectbox(
            "Board",
            ["BISE Peshawar (KPK)", "BISE Abbottabad", "BISE Swat", "Federal / Testing Agency"],
        )
        class_level = st.selectbox(
            "Class",
            ["Class 5", "Class 6", "Class 7", "Class 8", "Class 9", "Class 10"],
        )
        subject_name = st.text_input("Subject", placeholder="e.g., Physics, Computer Science, English")
        save_meta = st.form_submit_button("Save Metadata", type="primary")
    if save_meta:
        if not subject_name.strip():
            st.warning("Enter a subject name first.")
        else:
            st.session_state["admin_audit_logs"].append(
                f"Admin {admin_name} updated {board_name} / {class_level} / {subject_name.strip()}"
            )
            st.success("Metadata saved to current session.")

with tab_db:
    st.subheader("Database & Audit Logs")
    st.info(
        "SQLite on Streamlit Cloud is best for single-admin demos; use PostgreSQL with "
        "per-admin audit entries and optimistic version checks to prevent write locks or overwrites."
    )
    logs = st.session_state["admin_audit_logs"]
    if not logs:
        html(empty_html("No admin actions recorded in this session yet."))
    else:
        for entry in reversed(logs[-25:]):
            st.write(f"- {esc(entry)}")
