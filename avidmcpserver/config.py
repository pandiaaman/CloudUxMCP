"""
Configuration management for MediaCentral MCP Server
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # MediaCentral Configuration
    mcs_host: Optional[str] = None
    mcs_user: Optional[str] = None
    mcs_password: Optional[str] = None
    bearer_token: Optional[str] = None
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    
    # Server Configuration
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    
    # API Configuration
    api_timeout: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get global settings instance"""
    return settings
