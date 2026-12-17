
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    APP_NAME: str = "LeadFlow AI"
    APP_ENV: str = "development"
    DATABASE_URL: str = "sqlite:///./leadflow.db"

    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    MAX_LLM_RETRIES: int = 2
    LLM_TIMEOUT: int = 20
    MAX_AUTOMATED_MESSAGES: int = 2
    LOW_CONFIDENCE_THRESHOLD: float = 0.65

    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        extra="ignore"
    )


settings = Settings()
