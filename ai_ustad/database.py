import hashlib
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from config import DATABASE_PATH, UPLOAD_DIR, RESOURCE_DIR


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def compute_question_hash(stem: str, option_a: str = "", option_b: str = "", option_c: str = "", option_d: str = "") -> str:
    normalized = " | ".join(
        " ".join(part.lower().split())
        for part in (stem, option_a, option_b, option_c, option_d)
        if part
    )
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


@contextmanager
def get_db():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _ensure_column(conn, table: str, column: str, definition: str):
    existing = {
        row["name"]
        for row in conn.execute(f"PRAGMA table_info({table})").fetchall()
    }
    if column not in existing:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_db():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    RESOURCE_DIR.mkdir(parents=True, exist_ok=True)
    schema = """
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
      email TEXT, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'learner',
      preferred_language TEXT NOT NULL DEFAULT 'English', is_active INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS job_categories (
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL,
      description TEXT DEFAULT '', active INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS organisations (
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL,
      jurisdiction TEXT DEFAULT '', source_url TEXT DEFAULT '', active INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS job_posts (
      id INTEGER PRIMARY KEY AUTOINCREMENT, category_id INTEGER,
      organisation_id INTEGER, title TEXT NOT NULL, description TEXT DEFAULT '',
      syllabus_status TEXT DEFAULT 'Provisional', active INTEGER NOT NULL DEFAULT 1,
      FOREIGN KEY(category_id) REFERENCES job_categories(id),
      FOREIGN KEY(organisation_id) REFERENCES organisations(id)
    );
    CREATE TABLE IF NOT EXISTS syllabi (
      id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER,
      title TEXT NOT NULL, source_type TEXT DEFAULT 'Admin-added',
      source_reference TEXT DEFAULT '', verification_status TEXT DEFAULT 'Provisional',
      version TEXT DEFAULT '1.0', active INTEGER NOT NULL DEFAULT 1,
      FOREIGN KEY(post_id) REFERENCES job_posts(id)
    );
    CREATE TABLE IF NOT EXISTS subjects (
      id INTEGER PRIMARY KEY AUTOINCREMENT, syllabus_id INTEGER,
      title TEXT NOT NULL, sort_order INTEGER DEFAULT 0,
      FOREIGN KEY(syllabus_id) REFERENCES syllabi(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS chapters (
      id INTEGER PRIMARY KEY AUTOINCREMENT, subject_id INTEGER,
      title TEXT NOT NULL, sort_order INTEGER DEFAULT 0,
      FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS topics (
      id INTEGER PRIMARY KEY AUTOINCREMENT, chapter_id INTEGER,
      title TEXT NOT NULL, sort_order INTEGER DEFAULT 0,
      FOREIGN KEY(chapter_id) REFERENCES chapters(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS documents (
      id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER NOT NULL,
      title TEXT NOT NULL, file_path TEXT NOT NULL, page_count INTEGER DEFAULT 0,
      extraction_status TEXT DEFAULT 'Processed', created_at TEXT NOT NULL,
      FOREIGN KEY(owner_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS document_chunks (
      id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER NOT NULL,
      page_number INTEGER, chunk_index INTEGER, content TEXT NOT NULL,
      FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS resources (
      id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
      resource_type TEXT NOT NULL, description TEXT DEFAULT '', file_path TEXT DEFAULT '',
      agency TEXT DEFAULT '', job_category TEXT DEFAULT '', post_title TEXT DEFAULT '',
      subject TEXT DEFAULT '', chapter TEXT DEFAULT '', topic TEXT DEFAULT '',
      class_level TEXT DEFAULT '', board TEXT DEFAULT 'KPK',
      year TEXT DEFAULT '', language TEXT DEFAULT 'English', edition TEXT DEFAULT '',
      source_url TEXT DEFAULT '', source_status TEXT DEFAULT 'Unverified',
      permission_status TEXT DEFAULT 'Needs review', visibility TEXT DEFAULT 'Private',
      review_status TEXT DEFAULT 'Draft', uploaded_by INTEGER,
      use_for_ai INTEGER DEFAULT 0, use_for_quiz INTEGER DEFAULT 0,
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
      FOREIGN KEY(uploaded_by) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS resource_versions (
      id INTEGER PRIMARY KEY AUTOINCREMENT, resource_id INTEGER NOT NULL,
      version_number INTEGER NOT NULL, file_path TEXT NOT NULL,
      change_note TEXT DEFAULT '', uploaded_by INTEGER, created_at TEXT NOT NULL,
      FOREIGN KEY(resource_id) REFERENCES resources(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS questions (
      id INTEGER PRIMARY KEY AUTOINCREMENT, stem TEXT NOT NULL,
      option_a TEXT NOT NULL, option_b TEXT NOT NULL, option_c TEXT NOT NULL,
      option_d TEXT NOT NULL, correct_answer TEXT NOT NULL,
      explanation TEXT DEFAULT '', category TEXT DEFAULT '', post_title TEXT DEFAULT '',
      subject TEXT DEFAULT '', chapter TEXT DEFAULT '', topic TEXT DEFAULT '',
      difficulty TEXT DEFAULT 'Medium', language TEXT DEFAULT 'English',
      source_type TEXT DEFAULT 'AI-generated practice', source_reference TEXT DEFAULT '',
      question_hash TEXT DEFAULT '',
      created_by INTEGER, approved INTEGER DEFAULT 0, created_at TEXT NOT NULL,
      FOREIGN KEY(created_by) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS quizzes (
      id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER NOT NULL,
      title TEXT NOT NULL, description TEXT DEFAULT '', language TEXT DEFAULT 'English',
      mode TEXT DEFAULT 'Practice', time_limit_minutes INTEGER DEFAULT 0,
      source_type TEXT DEFAULT 'Mixed', created_at TEXT NOT NULL,
      FOREIGN KEY(owner_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS quiz_questions (
      quiz_id INTEGER NOT NULL, question_id INTEGER NOT NULL, sort_order INTEGER DEFAULT 0,
      PRIMARY KEY(quiz_id, question_id),
      FOREIGN KEY(quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE,
      FOREIGN KEY(question_id) REFERENCES questions(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS quiz_attempts (
      id INTEGER PRIMARY KEY AUTOINCREMENT, quiz_id INTEGER NOT NULL,
      user_id INTEGER NOT NULL, score INTEGER DEFAULT 0, total INTEGER DEFAULT 0,
      percentage REAL DEFAULT 0, duration_seconds INTEGER DEFAULT 0,
      started_at TEXT NOT NULL, submitted_at TEXT,
      FOREIGN KEY(quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE,
      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS attempt_answers (
      attempt_id INTEGER NOT NULL, question_id INTEGER NOT NULL,
      selected_answer TEXT DEFAULT '', is_correct INTEGER DEFAULT 0,
      PRIMARY KEY(attempt_id, question_id),
      FOREIGN KEY(attempt_id) REFERENCES quiz_attempts(id) ON DELETE CASCADE,
      FOREIGN KEY(question_id) REFERENCES questions(id)
    );
    CREATE TABLE IF NOT EXISTS saved_notes (
      id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
      title TEXT NOT NULL, content TEXT NOT NULL, source_reference TEXT DEFAULT '',
      created_at TEXT NOT NULL,
      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS audit_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id INTEGER,
      action TEXT NOT NULL, target TEXT DEFAULT '', details TEXT DEFAULT '',
      created_at TEXT NOT NULL,
      FOREIGN KEY(actor_id) REFERENCES users(id)
    );
    CREATE INDEX IF NOT EXISTS idx_chunks_doc_page
      ON document_chunks(document_id, page_number);
    CREATE INDEX IF NOT EXISTS idx_questions_chapter
      ON questions(subject, chapter, difficulty, approved);
    CREATE INDEX IF NOT EXISTS idx_attempts_user
      ON quiz_attempts(user_id, submitted_at);
    """
    with get_db() as conn:
        conn.executescript(schema)
        _ensure_column(conn, "resources", "class_level", "TEXT DEFAULT ''")
        _ensure_column(conn, "resources", "board", "TEXT DEFAULT 'KPK'")
        _ensure_column(conn, "questions", "question_hash", "TEXT DEFAULT ''")

        defaults = [
            ("Teaching / Education", "Teaching and education recruitment"),
            ("Administration and Management", "Administrative and management posts"),
            ("Clerical and Office Support", "Clerical and office support posts"),
            ("Police and Law Enforcement", "Police and law enforcement posts"),
            ("Technical and Engineering", "Technical and engineering posts"),
            ("Information Technology", "IT and computer science posts"),
            ("Health", "Health department posts"),
            ("Finance, Accounts and Audit", "Finance and accounts posts"),
            ("Revenue and Taxation", "Revenue and taxation posts"),
            ("General Competitive Examinations", "General competitive tests"),
        ]
        conn.executemany(
            "INSERT OR IGNORE INTO job_categories(name, description) VALUES (?,?)",
            defaults,
        )
        orgs = [
            "ETEA", "FPSC", "KPPSC", "PPSC", "SPSC",
            "BPSC", "AJKPSC", "NTS", "Department-specific",
        ]
        conn.executemany(
            "INSERT OR IGNORE INTO organisations(name) VALUES (?)",
            [(x,) for x in orgs],
        )


def log_action(actor_id, action, target="", details=""):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO audit_logs(actor_id,action,target,details,created_at) VALUES (?,?,?,?,?)",
            (actor_id, action, target, details, utc_now()),
        )
