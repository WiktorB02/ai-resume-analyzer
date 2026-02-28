from pydantic_settings import BaseSettings
from pydantic import Field, validator
from functools import lru_cache
from typing import List, Union, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log")
    ]
)


class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "AI Resume Analyzer"
    API_PREFIX: str = "/api"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development", description="Environment: development, staging, production")
    
    # Database settings
    DATABASE_URL: str = Field(..., description="PostgreSQL database URL")
    
    # Security settings
    SECRET_KEY: str = Field(..., min_length=32, description="Secret key for JWT encoding")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REMEMBER_ME_EXPIRE_DAYS: int = 7
    LOGIN_MAX_ATTEMPTS: int = 5
    LOGIN_LOCKOUT_MINUTES: int = 10
    
    # OpenAI settings
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_TIMEOUT: int = 60

    # Stripe billing settings
    STRIPE_SECRET_KEY: Optional[str] = Field(default=None, description="Stripe secret key")
    STRIPE_WEBHOOK_SECRET: Optional[str] = Field(default=None, description="Stripe webhook signing secret")
    STRIPE_PRICE_ID_PREMIUM: Optional[str] = Field(default=None, description="Stripe price ID for premium subscription")
    
    # OAuth provider settings
    GOOGLE_CLIENT_ID: Optional[str] = Field(default=None, description="Google OAuth client ID")
    GOOGLE_CLIENT_SECRET: Optional[str] = Field(default=None, description="Google OAuth client secret")
    
    FACEBOOK_CLIENT_ID: Optional[str] = Field(default=None, description="Facebook OAuth client ID")
    FACEBOOK_CLIENT_SECRET: Optional[str] = Field(default=None, description="Facebook OAuth client secret")
    
    APPLE_CLIENT_ID: Optional[str] = Field(default=None, description="Apple OAuth client ID")
    APPLE_CLIENT_SECRET: Optional[str] = Field(default=None, description="Apple OAuth client secret")
    
    LINKEDIN_CLIENT_ID: Optional[str] = Field(default=None, description="LinkedIn OAuth client ID")
    LINKEDIN_CLIENT_SECRET: Optional[str] = Field(default=None, description="LinkedIn OAuth client secret")
    
    GITHUB_CLIENT_ID: Optional[str] = Field(default=None, description="GitHub OAuth client ID")
    GITHUB_CLIENT_SECRET: Optional[str] = Field(default=None, description="GitHub OAuth client secret")
    
    DISCORD_CLIENT_ID: Optional[str] = Field(default=None, description="Discord OAuth client ID")
    DISCORD_CLIENT_SECRET: Optional[str] = Field(default=None, description="Discord OAuth client secret")
    
    # CORS settings
    BACKEND_CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="List of allowed CORS origins"
    )
    
    BACKEND_URL: str = Field(
        default="http://localhost:8000",
        description="Backend URL for OAuth callbacks"
    )

    FRONTEND_URL: str = Field(
        default="http://localhost:3000",
        description="Frontend URL for generating public share links"
    )
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("DATABASE_URL")
    def validate_database_url(cls, v: str) -> str:
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgresql+psycopg2://", "sqlite:///")):
            raise ValueError("DATABASE_URL must be a PostgreSQL or SQLite connection string")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
logger = logging.getLogger(__name__)
