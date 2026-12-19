
import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

def get_setting(name, default=""):
    try:
        value = st.secrets.get(name, None)
        if value is not None:
            return value
    except Exception:
        pass
    return os.getenv(name, default)

DATABASE_PATH = Path(get_setting("DATABASE_PATH", "data/ai_ustad.db"))
UPLOAD_DIR = Path(get_setting("UPLOAD_DIR", "data/uploads"))
RESOURCE_DIR = Path(get_setting("RESOURCE_DIR", "data/resources"))

if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH
if not UPLOAD_DIR.is_absolute():
    UPLOAD_DIR = BASE_DIR / UPLOAD_DIR
if not RESOURCE_DIR.is_absolute():
    RESOURCE_DIR = BASE_DIR / RESOURCE_DIR

MAX_UPLOAD_MB = int(get_setting("MAX_UPLOAD_MB", "20"))
MAX_PDF_PAGES = int(get_setting("MAX_PDF_PAGES", "300"))

GROQ_API_KEY = get_setting("GROQ_API_KEY")
GROQ_MODEL = get_setting(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)
