# AI Ustad — Government Jobs Preparation & PDF AI Tutor

A modular Streamlit MVP based on **AI Ustad PRD v2.1**. It provides a configurable government-job catalogue, multilingual Groq tutor, private PDF question answering, saved MCQ quizzes, quiz attempts, progress history, and an admin-managed resource library for past papers and preparation guides.

> AI Ustad is an independent study tool. It is not affiliated with ETEA, FPSC, KPPSC, NTS or any government department. AI-generated questions are practice questions, not official or guaranteed exam questions.

## 0. Design system (dark-blue glass UI)

The interface follows the AI Ustad reference design: deep-blue gradient canvas, glass panels, left sidebar, top search bar, and a dashboard with action cards, recent activity and a learning-progress ring with daily bars.

- `assets/theme.css` — all colours, glass panels, buttons, inputs and dashboard components. Edit this file to retune the look.
- `theme.py` — shared shell (`setup_page`) used by every page: sidebar navigation, top bar (search, updates, settings, profile) and login/role checks.
- `ui_art.py` — logo, hero illustration, icons and the HTML blocks (pure Python, no Streamlit).
- `dashboard_service.py` — recent activity, weekly quiz progress and the top-bar search.
- `.streamlit/config.toml` — dark base theme and hides Streamlit's default page list (the custom sidebar replaces it).
- Pages: Home (sign-in), Dashboard, My Library, AI Tools (PDF tutor + summaries), Job Prep, Quizzes, Analytics, Admin (staff only), Settings.

Check the data helpers with `python tests_design.py` (no Streamlit needed).

## 1. Features in this MVP

- Learner registration and sign-in with bcrypt password hashing. New members are signed in automatically and stay signed in on that device for 90 days (untick "Keep me signed in" on shared computers).
- Forgot password: a 6-digit code is e-mailed (valid 15 min, 5 tries). Needs the `SMTP_*` settings. Admins can also reset any learner's password in Admin Panel > Users, and learners can change their password in Settings.
- Roles: learner, reviewer, admin and super_admin.
- Admin-managed job categories, recruiting organisations, posts, syllabi, subjects, chapters and topics.
- English, Urdu and Pashto AI explanations through Groq.
- PDF upload, text extraction, page-aware chunking and lexical RAG retrieval.
- PDF answers include retrieved document title/page context; the AI is instructed to acknowledge missing evidence.
- Generate MCQs from pasted source material, validate the JSON shape and save questions into reusable quizzes.
- Practice quiz attempts, scoring, answer review and attempt history.
- Admin resource upload for ETEA and other agency past papers, guides, books, notes, solved papers and syllabi.
- Draft/review/publish workflow and public learner resource library.
- Basic audit log for key administrative actions.
- Dashboard with recent activity, quiz-score progress ring and daily bars, plus global search.
- PDF summaries (key points, short or detailed) in English, Urdu or Pashto.

## 2. Requirements

- Python 3.10 or newer (Python 3.11 is a good choice).
- A Groq API key for AI features.
- Git and a GitHub account for version control.

## 3. Local installation (Windows)

Open PowerShell in the project folder:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set:
- `SMTP_USER` / `SMTP_PASSWORD` (Gmail address + Gmail *App password*) so the Forgot-password e-mails can be sent, and a long random `APP_SECRET`.
- `GROQ_API_KEY` to your own Groq API key.
- `BOOTSTRAP_ADMIN_PASSWORD` to a strong password of at least 10 characters.
- Optionally change `GROQ_MODEL` if your Groq account supports a different model.

Run:

```powershell
streamlit run app.py
```

The first run creates the super administrator if there is no super-admin account and `BOOTSTRAP_ADMIN_PASSWORD` is configured. Sign in using the bootstrap username/password from `.env`. **Change/remove the bootstrap password after the first successful setup.**

## 4. GitHub upload

1. Create a private GitHub repository named `ai-ustad`.
2. Do not upload `.env`, database files, private PDFs or resource files.
3. From the project folder:

```bash
git init
git add .
git commit -m "Initial AI Ustad MVP"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ai-ustad.git
git push -u origin main
```

4. Add secrets in the deployment platform settings. Never put API keys in Python source code or commit them to GitHub.

## 5. Streamlit Community Cloud deployment

1. Push the project to GitHub.
2. Create a new app in Streamlit Community Cloud and select `app.py`.
3. Add secrets using the app's Secrets settings. Example:

```toml
GROQ_API_KEY = "your-key"
GROQ_MODEL = "llama-3.3-70b-versatile"
BOOTSTRAP_ADMIN_USERNAME = "admin"
BOOTSTRAP_ADMIN_PASSWORD = "use-a-strong-unique-password"
BOOTSTRAP_ADMIN_EMAIL = "admin@example.com"
DATABASE_PATH = "data/ai_ustad.db"
UPLOAD_DIR = "data/uploads"
RESOURCE_DIR = "data/resources"
```

The free hosting filesystem may be ephemeral and is not a reliable permanent file store. For real users, move SQLite and uploaded files to managed persistent database/object storage before launch.

## 6. First administrator workflow

1. Sign in as the bootstrap super administrator.
2. Open **Admin Panel**.
3. Add or confirm job categories and recruiting organisations.
4. Add job posts and their initial syllabus records.
5. Add subjects, chapters and topics.
6. Upload past papers, guides, notes and syllabi as drafts.
7. Verify the source and copyright/permission status before publishing.
8. Learners can then browse published public resources.

The seed catalogue contains category and agency names only. It intentionally does not invent official posts, syllabi, past papers, answers or recruitment dates. Add verified source details through the admin panel.

## 7. Important technical limitations (MVP)

- RAG retrieval currently uses a lightweight lexical ranking method, not a vector embedding database. This is a simple, low-cost first implementation. Semantic embeddings/FAISS or Chroma can be added as a separate upgrade after retrieval evaluation.
- OCR for scanned/image-only PDFs is not included. The app reports when no selectable text is found.
- The PDF tutor indexes personal uploads. Admin resource records are published in the resource library; automatic indexing of admin resources into the RAG index is a next integration step.
- The quiz generator accepts pasted source material in this first version. Direct one-click quiz generation from a selected PDF/resource is a planned integration.
- Quiz timer configuration is stored, but an enforced countdown and resumable attempts are not yet implemented.
- Past-paper PDFs are downloadable resources. Question-by-question scoring is available only for questions entered or generated into the structured question bank and checked by a human.
- This MVP is suitable for development and controlled demonstration, not public production use without security review, persistent storage, backups, rate limits, privacy policy and stronger audit controls.

## 8. Suggested team split (3 members)

- Member 1 — Streamlit UI, navigation, language/RTL improvements and integration.
- Member 2 — PDF extraction, RAG retrieval, Groq prompts, multilingual testing and question generation.
- Member 3 — Database, authentication, admin catalogue/resource workflows, quiz engine and tests.

Use feature branches, small commits and pull requests. Never share the `.env` file.

## 9. Troubleshooting

- **Groq key error:** check `.env`, restart Streamlit, and verify the key is active.
- **Model not available:** set `GROQ_MODEL` to a model enabled for your Groq account.
- **PDF has no text:** it may be scanned; OCR is not included yet.
- **Admin account not created:** set `BOOTSTRAP_ADMIN_PASSWORD`, restart the app, and check whether a super-admin already exists.
- **Database locked:** close duplicate app processes and ensure the database is on a local writable disk.

## 10. Before production

Implement persistent PostgreSQL/object storage, migrations, email verification, rate limiting, CSRF/session hardening, virus scanning, full resource-to-RAG integration, OCR, automated tests, backups, monitoring, privacy/retention controls and a security review.
