import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def setting(name, default=""):
    value = os.getenv(name)
    if value not in (None, ""):
        return value
    try:
        import streamlit as st
        return st.secrets.get(name, default)
    except Exception:
        return default

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "data/ai_ustad.db"))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "data/uploads"))
RESOURCE_DIR = Path(os.getenv("RESOURCE_DIR", "data/resources"))
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH
if not UPLOAD_DIR.is_absolute():
    UPLOAD_DIR = BASE_DIR / UPLOAD_DIR
if not RESOURCE_DIR.is_absolute():
    RESOURCE_DIR = BASE_DIR / RESOURCE_DIR

MAX_UPLOAD_MB = int(setting("MAX_UPLOAD_MB", "20"))
MAX_PDF_PAGES = int(setting("MAX_PDF_PAGES", "300"))
GROQ_API_KEY = setting("GROQ_API_KEY", "")
GROQ_MODEL = setting("GROQ_MODEL", "llama-3.3-70b-versatile")
BOOTSTRAP_ADMIN_USERNAME = setting("BOOTSTRAP_ADMIN_USERNAME", "admin")
BOOTSTRAP_ADMIN_PASSWORD = setting("BOOTSTRAP_ADMIN_PASSWORD", "")
BOOTSTRAP_ADMIN_EMAIL = setting("BOOTSTRAP_ADMIN_EMAIL", "")

# Security / e-mail (needed for "Forgot password" codes)
APP_SECRET = setting("APP_SECRET", "")
SMTP_HOST = setting("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(setting("SMTP_PORT", "587"))
SMTP_USER = setting("SMTP_USER", "")
SMTP_PASSWORD = setting("SMTP_PASSWORD", "")
SMTP_FROM = setting("SMTP_FROM", "") or SMTP_USER
