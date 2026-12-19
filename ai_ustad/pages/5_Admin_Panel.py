import uuid
import streamlit as st
from auth import require_roles, create_user
from database import get_db, utc_now, log_action
from config import RESOURCE_DIR
from utils import validate_pdf_upload, safe_filename

st.set_page_config(page_title="Admin Panel", page_icon="⚙️", layout="wide")

st.markdown(
    """
    <style>
      .block-container {
        padding-bottom: 5.5rem;
      }
      [data-testid="stHeaderActionElements"] {
        display: none;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

admin = require_roles("admin", "super_admin", "reviewer")
st.title("Administration")

if admin["role"] == "reviewer":
    tabs = st.tabs(["Review resources", "Review questions"])
else:
    tabs = st.tabs(
        ["Job catalogue", "Resources", "Users", "Audit log", "Review resources"]
    )

if admin["role"] != "reviewer":
    with tabs[0]:
        st.subheader("Add job catalogue records")

        with st.form("category_form"):
            name = st.text_input("New job category")
            desc = st.text_input("Description")
            save = st.form_submit_button("Add category")
        if save and name.strip():
            try:
                with get_db() as conn:
                    conn.execute(
                        "INSERT INTO job_categories(name,description) VALUES (?,?)",
                        (name.strip(), desc),
                    )
                log_action(admin["id"], "create_category", name)
                st.success("Category added.")
            except Exception as exc:
                st.error(str(exc))

        with st.form("org_form"):
            org = st.text_input("Recruiting organisation / testing agency (e.g. ETEA)")
            jurisdiction = st.text_input("Jurisdiction")
            org_save = st.form_submit_button("Add organisation")
        if org_save and org.strip():
            try:
                with get_db() as conn:
                    conn.execute(
                        "INSERT INTO organisations(name,jurisdiction) VALUES (?,?)",
                        (org.strip(), jurisdiction),
                    )
                log_action(admin["id"], "create_organisation", org)
                st.success("Organisation added.")
            except Exception as exc:
                st.error(str(exc))

        with st.form("post_form"):
            with get_db() as conn:
                cats = conn.execute(
                    "SELECT * FROM job_categories ORDER BY name"
                ).fetchall()
                orgs = conn.execute(
                    "SELECT * FROM organisations ORDER BY name"
                ).fetchall()
            cat_map = {x["name"]: x["id"] for x in cats}
            org_map = {x["name"]: x["id"] for x in orgs}
            cat_name = st.selectbox("Category", list(cat_map))
            org_name = st.selectbox("Organisation", list(org_map))
            post_title = st.text_input("Post title")
            post_desc = st.text_area("Post description")
            syllabus_status = st.selectbox(
                "Syllabus status",
                [
                    "Official-source verified",
                    "Admin-added",
                    "User-provided",
                    "Provisional",
                ],
            )
            post_save = st.form_submit_button("Add post")
        if post_save and post_title.strip():
            with get_db() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO job_posts(
                        category_id,organisation_id,title,description,syllabus_status
                    )
                    VALUES (?,?,?,?,?)
                    """,
                    (
                        cat_map[cat_name],
                        org_map[org_name],
                        post_title.strip(),
                        post_desc,
                        syllabus_status,
                    ),
                )
                post_id = cur.lastrowid
                conn.execute(
                    """
                    INSERT INTO syllabi(
                        post_id,title,source_type,verification_status
                    )
                    VALUES (?,?,?,?)
                    """,
                    (
                        post_id,
                        "General / custom syllabus",
                        "Admin-added",
                        syllabus_status,
                    ),
                )
            log_action(admin["id"], "create_job_post", post_title)
            st.success("Post and starter syllabus added. Add subjects and chapters below.")

        st.markdown("#### Add subject, chapter and topic")
        with get_db() as conn:
            syllabus_rows = conn.execute(
                """
                SELECT s.id, s.title, p.title AS post_title
                FROM syllabi s
                JOIN job_posts p ON p.id=s.post_id
                ORDER BY p.title
                """
            ).fetchall()
        if syllabus_rows:
            smap = {
                f"{r['post_title']} — {r['title']} (#{r['id']})": r["id"]
                for r in syllabus_rows
            }
            selected_syllabus = st.selectbox("Syllabus", list(smap))
            with get_db() as conn:
                subjects = conn.execute(
                    "SELECT * FROM subjects WHERE syllabus_id=?",
                    (smap[selected_syllabus],),
                ).fetchall()
            with st.form("subject_form"):
                subject_name = st.text_input("Subject name")
                subject_save = st.form_submit_button("Add subject")
            if subject_save and subject_name.strip():
                with get_db() as conn:
                    conn.execute(
                        "INSERT INTO subjects(syllabus_id,title) VALUES (?,?)",
                        (smap[selected_syllabus], subject_name.strip()),
                    )
                st.success("Subject added.")
            if subjects:
                subj_map = {x["title"]: x["id"] for x in subjects}
                selected_subject = st.selectbox("Subject for chapter", list(subj_map))
                with st.form("chapter_form"):
                    chapter_name = st.text_input("Chapter name")
                    chapter_save = st.form_submit_button("Add chapter")
                if chapter_save and chapter_name.strip():
                    with get_db() as conn:
                        conn.execute(
                            "INSERT INTO chapters(subject_id,title) VALUES (?,?)",
                            (subj_map[selected_subject], chapter_name.strip()),
                        )
                    st.success("Chapter added.")
                with get_db() as conn:
                    chapter_rows = conn.execute(
                        "SELECT * FROM chapters WHERE subject_id=?",
                        (subj_map[selected_subject],),
                    ).fetchall()
                if chapter_rows:
                    ch_map = {x["title"]: x["id"] for x in chapter_rows}
                    selected_chapter = st.selectbox("Chapter for topic", list(ch_map))
                    with st.form("topic_form"):
                        topic_name = st.text_input("Topic name")
                        topic_save = st.form_submit_button("Add topic")
                    if topic_save and topic_name.strip():
                        with get_db() as conn:
                            conn.execute(
                                "INSERT INTO topics(chapter_id,title) VALUES (?,?)",
                                (ch_map[selected_chapter], topic_name.strip()),
                            )
                        st.success("Topic added.")

    with tabs[1]:
        st.subheader("Upload and manage resources")
        with st.form("resource_upload", clear_on_submit=True):
            title = st.text_input("Resource title")
            rtype = st.selectbox(
                "Resource type",
                [
                    "Past paper",
                    "Preparation guide",
                    "Book",
                    "Study notes",
                    "Solved paper",
                    "Syllabus",
                    "Recruitment advertisement",
                    "Practice resource",
                ],
            )
            agency = st.text_input("Testing agency / organisation (e.g. ETEA)")
            category = st.text_input("Job category")
            post = st.text_input("Post title")
            subject = st.text_input("Subject")
            chapter = st.text_input("Chapter")
            topic = st.text_input("Topic")
            class_level = st.selectbox(
                "Class (KPK)", ["", "5", "6", "7", "8", "9", "10"]
            )
            board = st.text_input("Board / Publisher", value="KPK")
            year = st.text_input("Year")
            language = st.selectbox(
                "Language", ["English", "Urdu", "Pashto", "Multiple"]
            )
            edition = st.text_input("Edition")
            description = st.text_area("Description")
            source_url = st.text_input("Source URL or reference")
            source_status = st.selectbox(
                "Source status",
                [
                    "Official-source verified",
                    "Admin-reviewed",
                    "User-submitted",
                    "Unverified",
                    "AI-generated",
                ],
            )
            permission = st.selectbox(
                "Copyright / permission status",
                [
                    "Permission confirmed",
                    "Publicly available with permitted use",
                    "Link only / do not redistribute",
                    "Needs review",
                ],
            )
            visibility = st.selectbox("Visibility", ["Private", "Public"])
            uploaded = st.file_uploader(
                "PDF file (optional if providing source URL)", type=["pdf"]
            )
            use_ai = st.checkbox("Allow as RAG source after publication")
            use_quiz = st.checkbox("Allow as quiz-generation source after publication")
            upload_submit = st.form_submit_button("Save as draft")

        if upload_submit:
            try:
                if not title.strip():
                    raise ValueError("Resource title is required.")
                path = ""
                if uploaded:
                    raw = validate_pdf_upload(uploaded)
                    path_obj = (
                        RESOURCE_DIR
                        / f"resource_{uuid.uuid4().hex}_{safe_filename(uploaded.name)}"
                    )
                    path_obj.write_bytes(raw)
                    path = str(path_obj)
                if not path and not source_url.strip():
                    raise ValueError("Upload a PDF or provide a source URL.")

                now = utc_now()
                with get_db() as conn:
                    cur = conn.execute(
                        """
                        INSERT INTO resources(
                            title,resource_type,description,file_path,agency,job_category,
                            post_title,subject,chapter,topic,class_level,board,year,language,
                            edition,source_url,source_status,permission_status,visibility,
                            review_status,uploaded_by,use_for_ai,use_for_quiz,created_at,updated_at
                        )
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'Draft',?,?,?,?,?)
                        """,
                        (
                            title.strip(),
                            rtype,
                            description,
                            path,
                            agency,
                            category,
                            post,
                            subject,
                            chapter,
                            topic,
                            class_level,
                            board.strip() or "KPK",
                            year,
                            language,
                            edition,
                            source_url.strip(),
                            source_status,
                            permission,
                            visibility,
                            admin["id"],
                            int(use_ai),
                            int(use_quiz),
                            now,
                            now,
                        ),
                    )
                    rid = cur.lastrowid
                    if path:
                        conn.execute(
                            """
                            INSERT INTO resource_versions(
                                resource_id,version_number,file_path,change_note,uploaded_by,created_at
                            )
                            VALUES (?,?,?,?,?,?)
                            """,
                            (rid, 1, path, "Initial upload", admin["id"], now),
                        )
                log_action(admin["id"], "upload_resource", str(rid), title)
                st.success(
                    f"Resource #{rid} saved as Draft. It is not visible to learners until reviewed and published."
                )
            except Exception as exc:
                st.error(str(exc))

    with tabs[2]:
        st.subheader("Create user account")
        with st.form("create_user"):
            uname = st.text_input("Username")
            email = st.text_input("Email")
            pwd = st.text_input("Temporary password (10+ characters)", type="password")
            role_choices = (
                ["learner", "reviewer", "admin"]
                if admin["role"] == "super_admin"
                else ["learner", "reviewer"]
            )
            role = st.selectbox("Role", role_choices)
            user_submit = st.form_submit_button("Create user")
        if user_submit:
            try:
                create_user(
                    uname,
                    pwd,
                    email,
                    role,
                    st.session_state.get("lang", "English"),
                )
                log_action(admin["id"], "create_user", uname, role)
                st.success("User created.")
            except Exception as exc:
                st.error(str(exc))

        with get_db() as conn:
            users = conn.execute(
                "SELECT id,username,email,role,is_active,created_at FROM users ORDER BY id DESC"
            ).fetchall()
        st.dataframe([dict(x) for x in users], use_container_width=True)

    with tabs[3]:
        if admin["role"] == "super_admin":
            with get_db() as conn:
                logs = conn.execute(
                    "SELECT * FROM audit_logs ORDER BY id DESC LIMIT 200"
                ).fetchall()
            st.dataframe([dict(x) for x in logs], use_container_width=True)
        else:
            st.info("Audit logs are restricted to the super administrator.")

    review_tab = tabs[4]
else:
    review_tab = tabs[0]

with review_tab:
    st.subheader("Review and publish resources")
    with get_db() as conn:
        pending = conn.execute(
            """
            SELECT * FROM resources
            WHERE review_status IN ('Draft','Pending Review')
            ORDER BY id DESC
            """
        ).fetchall()
    if not pending:
        st.info("No resources are waiting for review.")
    perm_choices = [
        "Permission confirmed",
        "Publicly available with permitted use",
        "Link only / do not redistribute",
        "Needs review",
    ]
    for r in pending:
        with st.expander(f"#{r['id']} · {r['title']} · {r['resource_type']}"):
            st.write(
                f"Class: {r['class_level'] or 'N/A'} | Board: {r['board'] or 'KPK'} | Agency: {r['agency']} | Year: {r['year']}"
            )
            st.write(
                f"Source status: {r['source_status']} | Permission: {r['permission_status']}"
            )
            st.write(f"Source: {r['source_url'] or 'Uploaded PDF'}")
            default_perm = (
                r["permission_status"]
                if r["permission_status"] in perm_choices
                else "Needs review"
            )
            new_perm = st.selectbox(
                "Permission status",
                perm_choices,
                index=perm_choices.index(default_perm),
                key=f"perm_{r['id']}",
            )
            decision = st.selectbox(
                "Decision",
                ["Pending Review", "Published", "Rejected"],
                key=f"decision_{r['id']}",
            )
            if st.button("Save review decision", key=f"review_{r['id']}"):
                if decision == "Published" and new_perm in (
                    "Needs review",
                    "Link only / do not redistribute",
                ):
                    st.error(
                        "Resolve permission status before publishing a downloadable resource."
                    )
                else:
                    with get_db() as conn:
                        conn.execute(
                            """
                            UPDATE resources
                            SET permission_status=?, review_status=?, updated_at=?
                            WHERE id=?
                            """,
                            (new_perm, decision, utc_now(), r["id"]),
                        )
                    log_action(
                        admin["id"],
                        "review_resource",
                        str(r["id"]),
                        f"{decision} ({new_perm})",
                    )
                    st.success(f"Resource marked {decision}.")
                    st.rerun()

if admin["role"] == "reviewer":
    with tabs[1]:
        st.subheader("Review pending MCQs")
        with get_db() as conn:
            pending_qs = conn.execute(
                "SELECT * FROM questions WHERE approved=0 ORDER BY id DESC LIMIT 50"
            ).fetchall()
        if not pending_qs:
            st.info("No questions waiting for review.")
        for q in pending_qs:
            with st.expander(
                f"Q#{q['id']} · {q['subject']} · {q['chapter']} ({q['source_type']})"
            ):
                st.write(q["stem"])
                st.caption(
                    f"Correct: {q['correct_answer']} | Ref: {q['source_reference'] or 'N/A'}"
                )
                if st.button("Approve MCQ", key=f"approve_q_{q['id']}"):
                    with get_db() as conn:
                        conn.execute(
                            "UPDATE questions SET approved=1 WHERE id=?", (q["id"],)
                        )
                    log_action(
                        admin["id"], "approve_question", str(q["id"]), q["chapter"]
                    )
                    st.success("MCQ approved.")
                    st.rerun()
