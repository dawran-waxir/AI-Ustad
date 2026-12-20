import hashlib
from database import get_db, utc_now


def compute_pdf_hash(pdf_bytes_or_text):
    if isinstance(pdf_bytes_or_text, bytes):
        data = pdf_bytes_or_text
    else:
        data = str(pdf_bytes_or_text).encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]


def save_questions(user_id, questions, language="English", source_type="AI-generated practice",
                   category="", post_title="", subject="", chapter="",
                   pdf_hash="", pdf_only=False):
    ids = []
    effective_source_type = "PDF-only" if pdf_only else source_type
    effective_category = f"pdf:{pdf_hash}" if (pdf_only and pdf_hash) else category
    with get_db() as conn:
        for q in questions:
            cur = conn.execute("""
              INSERT INTO questions(stem,option_a,option_b,option_c,option_d,correct_answer,
                explanation,category,post_title,subject,chapter,topic,difficulty,language,
                source_type,created_by,approved,created_at)
              VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,?)
            """, (q["stem"], q["A"], q["B"], q["C"], q["D"], q["answer"],
                  q.get("explanation",""), effective_category, post_title, subject, chapter,
                  q.get("topic",""), q.get("difficulty","Medium"), language,
                  effective_source_type, user_id, utc_now()))
            ids.append(cur.lastrowid)
    return ids


def create_quiz(user_id, title, question_ids, language="English", mode="Practice",
                time_limit=0, description=""):
    if not question_ids:
        raise ValueError("A quiz must contain at least one question.")
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO quizzes(owner_id,title,description,language,mode,time_limit_minutes,created_at) VALUES (?,?,?,?,?,?,?)",
            (user_id, title, description, language, mode, int(time_limit), utc_now())
        )
        quiz_id = cur.lastrowid
        for order, qid in enumerate(question_ids):
            conn.execute("INSERT INTO quiz_questions(quiz_id,question_id,sort_order) VALUES (?,?,?)",
                         (quiz_id, qid, order))
    return quiz_id


def get_user_quizzes(user_id):
    with get_db() as conn:
        return conn.execute("SELECT * FROM quizzes WHERE owner_id=? ORDER BY id DESC", (user_id,)).fetchall()


def get_quiz_questions(quiz_id):
    with get_db() as conn:
        return conn.execute("""
          SELECT q.* FROM questions q JOIN quiz_questions qq ON q.id=qq.question_id
          WHERE qq.quiz_id=? ORDER BY qq.sort_order
        """, (quiz_id,)).fetchall()


def get_pdf_quiz_questions(quiz_id, pdf_hash=""):
    with get_db() as conn:
        if pdf_hash:
            return conn.execute("""
              SELECT q.* FROM questions q JOIN quiz_questions qq ON q.id=qq.question_id
              WHERE qq.quiz_id=? AND q.source_type='PDF-only' AND q.category=?
              ORDER BY qq.sort_order
            """, (quiz_id, f"pdf:{pdf_hash}")).fetchall()
        return conn.execute("""
          SELECT q.* FROM questions q JOIN quiz_questions qq ON q.id=qq.question_id
          WHERE qq.quiz_id=? AND q.source_type='PDF-only'
          ORDER BY qq.sort_order
        """, (quiz_id,)).fetchall()


def submit_attempt(user_id, quiz_id, answers, duration_seconds=0):
    questions = get_quiz_questions(quiz_id)
    score = sum(1 for q in questions if answers.get(str(q["id"]), "") == q["correct_answer"])
    total = len(questions)
    percentage = (score / total * 100) if total else 0
    with get_db() as conn:
        cur = conn.execute("""
          INSERT INTO quiz_attempts(quiz_id,user_id,score,total,percentage,duration_seconds,started_at,submitted_at)
          VALUES (?,?,?,?,?,?,?,?)
        """, (quiz_id,user_id,score,total,percentage,int(duration_seconds),utc_now(),utc_now()))
        attempt_id = cur.lastrowid
        for q in questions:
            selected = answers.get(str(q["id"]), "")
            conn.execute("""
              INSERT INTO attempt_answers(attempt_id,question_id,selected_answer,is_correct)
              VALUES (?,?,?,?)
            """, (attempt_id,q["id"],selected,int(selected == q["correct_answer"])))
    return {"attempt_id": attempt_id, "score": score, "total": total, "percentage": percentage}


def get_attempt_history(user_id):
    with get_db() as conn:
        return conn.execute("""
          SELECT a.*, q.title AS quiz_title FROM quiz_attempts a
          JOIN quizzes q ON q.id=a.quiz_id WHERE a.user_id=? ORDER BY a.id DESC
        """, (user_id,)).fetchall()
