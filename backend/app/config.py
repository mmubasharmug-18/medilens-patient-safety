import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SEED_DIR = BASE_DIR / "data" / "seed"
DB_PATH = Path(os.getenv("MEDILENS_DB", BASE_DIR / "data" / "medilens.db"))
APP_VERSION = "0.6.0"

SCHEMA_VERSION = 6

STORAGE_DIR = DB_PATH.parent
MODELS_DIR = Path(os.getenv("MEDILENS_MODELS", BASE_DIR / "models"))
BACKUP_DIR = Path(os.getenv("MEDILENS_BACKUPS", STORAGE_DIR / "backups"))

SESSION_HOURS = int(os.getenv("MEDILENS_SESSION_HOURS", "8"))
MAX_FAILED_LOGINS = 5
LOCK_MINUTES = 15
MIN_PASSWORD_LENGTH = 8
COOKIE_NAME = "medilens_session"

DEMO_USERNAME = "demo"
DEMO_PASSWORD = os.environ.get("MEDILENS_DEMO_PASSWORD", "Demo-Account-2026")
DEMO_ENABLED = os.environ.get("MEDILENS_DEMO", "on").lower() != "off"

OLLAMA_ENABLED = os.environ.get("MEDILENS_OLLAMA", "on").lower() != "off"
OLLAMA_URL = os.environ.get("MEDILENS_OLLAMA_URL", "http://host.docker.internal:11434").rstrip("/")
OLLAMA_MODEL = os.environ.get("MEDILENS_OLLAMA_MODEL", "").strip()

LLM_LANGUAGES = {item.strip() for item in os.environ.get("MEDILENS_LLM_LANGUAGES", "en").split(",") if item.strip()}
TTS_ONLINE = os.environ.get("MEDILENS_TTS_ONLINE", "off").lower() == "on"
