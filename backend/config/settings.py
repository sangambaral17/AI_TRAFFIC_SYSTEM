"""
Configuration Management using Pydantic Settings

Centralized configuration with environment-based settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Supports multiple environments: development, staging, production
    """
    # Environment
    environment: str = Field(default="development", description="Environment name")
    
    # Database
    database_url: str = Field(
        default="sqlite:///./data/aitms_dev.db",
        description="Database connection URL"
    )
    sql_echo: bool = Field(default=False, description="Echo SQL queries to console")
    
    # API
    api_title: str = Field(default="AITMS Phase-1A API", description="API title")
    api_version: str = Field(default="1.0.0", description="API version")
    api_prefix: str = Field(default="/api", description="API route prefix")
    
    # CORS
    cors_origins: list[str] = Field(
        default=["http://localhost:8080", "http://localhost:3000"],
        description="Allowed CORS origins"
    )
    
    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    
    # Security (for future use)
    secret_key: Optional[str] = Field(default=None, description="Secret key for JWT")
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Get application settings.
    
    Returns:
        Settings instance
    """
    return settings
