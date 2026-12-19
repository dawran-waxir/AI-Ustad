# UI & Functional Test Report

## Working
- Student registration/login works; session persists.
- Admin Panel correctly blocks student access.
- Sidebar pages load: Job Preparation, PDF Tutor, Quiz Center, Resource Library, My Progress.

## Issues Found
1. Sidebar item `app` should be renamed **Home / Dashboard**.
2. Hide **Admin Panel** from Student/Guest sidebar.
3. Add sample data: job posts, past papers/resources, progress cards.
4. Improve UI styling: cards, spacing, icons, consistent English/Urdu labels.
5. Chat error: `ModuleNotFoundError` at `app.py` line 343 in `stream_answer()` — verify `requirements.txt`.

## Tested by
Muhammad Nabi (`muhammadnabi-hue`) — Cohort 12 Mid-Term Hackathon
