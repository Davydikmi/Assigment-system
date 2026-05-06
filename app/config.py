import os
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv("SECRET_KEY", None)
    if not SECRET_KEY or SECRET_KEY == "your-secret-key-change-in-production":
        logger.warning("⚠️  SECRET_KEY is not configured. Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(32))\"")
        SECRET_KEY = "dev-key-change-in-production-" + os.urandom(16).hex()
    
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
    STATIC_FOLDER = os.path.join(os.path.dirname(__file__), "static")
    TEMPLATES_FOLDER = os.path.join(os.path.dirname(__file__), "templates")
    MAX_UPLOAD_SIZE = 30 * 1024 * 1024  # 30 MB
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    BLOCKCHAIN_DIFFICULTY = 2
    SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "session")
    ITEMS_PER_PAGE = 10

    class Settings:
        app_name = "Student Work Submission System"
        app_version = "1.0.0"


config = Config()

# Ensure upload folder exists
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
logger.info(f"Upload folder: {config.UPLOAD_FOLDER}")

