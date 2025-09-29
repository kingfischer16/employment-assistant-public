from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path
import secrets

class Settings(BaseSettings):
    database_url: str = "postgresql://applyza_user:applyza_password@localhost:5432/applyza_db"
    secret_key: str = ""
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    gemini_api_key: Optional[str] = None
    environment: str = "development"

    # Logging configuration
    log_level: str = "INFO"
    debug_mode: bool = False

    # Content length limits (configurable)
    cover_letter_min_length: int = 20
    cover_letter_max_length: int = 10000
    cv_min_length: int = 100
    cv_max_length: int = 12000
    job_description_max_length: int = 50000

    # Secure file paths
    project_root: Path = Path(__file__).parent.parent.parent.parent
    prompts_dir: Path = project_root / "prompts"
    
    class Config:
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Generate a secure random secret key if not provided via environment
        if not self.secret_key or self.secret_key == "your-secret-key-here":
            self.secret_key = secrets.token_urlsafe(32)

        # Set debug mode based on environment
        if self.environment.lower() == "development":
            self.debug_mode = True

settings = Settings()