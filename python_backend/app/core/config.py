from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Server
    APP_NAME: str = "AutoCaptions"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    API_V1_STR: str = "/api/v1"

    # Database
    DATABASE_URL: str
    SQLALCHEMY_ECHO: bool = False

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Files
    MAX_FILE_SIZE: int = 104857600  # 100MB
    UPLOAD_DIR: str = "./uploads"
    TEMP_DIR: str = "./temp"
    ALLOWED_VIDEO_FORMATS: List[str] = ["mp4", "mov", "webm"]

    # FFmpeg
    FFMPEG_PATH: str = "ffmpeg"
    FFPROBE_PATH: str = "ffprobe"

    # Transcription
    STT_PROVIDER: str = "WHISPER"
    WHISPER_API_KEY: str = ""
    ASSEMBLYAI_API_KEY: str = ""
    VOSK_MODEL_PATH: str = "./models/vosk-model"

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""
    REDIS_DB: int = 0

    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # Features
    ENABLE_DOCS: bool = True
    ENABLE_RATE_LIMITING: bool = True
    ENABLE_AUTHENTICATION: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def redis_url(self) -> str:
        """Build Redis URL from components"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    def validate_config(self) -> None:
        """Validate critical configuration in production"""
        if self.ENVIRONMENT == "production":
            if self.SECRET_KEY == "your-super-secret-key-change-this-in-production":
                raise ValueError("SECRET_KEY must be changed in production")
            if self.DEBUG:
                raise ValueError("DEBUG must be False in production")
            if self.STT_PROVIDER == "WHISPER" and not self.WHISPER_API_KEY:
                raise ValueError("WHISPER_API_KEY must be set when using Whisper provider")


# Load settings
settings = Settings()

# Validate on startup
settings.validate_config()
