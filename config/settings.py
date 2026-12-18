
import os
from dotenv import load_dotenv

# Load .env for local development.
# Render environment variables will also be read automatically.
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(BASE_DIR, ".env"))


# ==========================================
# GROQ CONFIGURATION
# ==========================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


# ==========================================
# EMAIL CONFIGURATION
# ==========================================

MAIL_SERVER = os.getenv(
    "MAIL_SERVER",
    "smtp.gmail.com"
)

MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))

MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")


# ==========================================
# COMPLAINT ADMIN EMAIL
# ==========================================

COMPLAINT_ADMIN_EMAIL = os.getenv(
    "COMPLAINT_ADMIN_EMAIL"
)


# ==========================================
# FLASK SECRET KEY
# ==========================================

SECRET_KEY = os.getenv("SECRET_KEY")


# ==========================================
# VALIDATION
# ==========================================

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from environment variables.")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from environment variables.")
