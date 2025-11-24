"""
Application configuration using Pydantic Settings
"""
import json
from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Configuration
    APP_NAME: str = "Medical Prep Platform"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"
    
    # Server Configuration
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8001
    
    # MongoDB Configuration
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "medical_prep_db"
    
    # Qdrant Configuration
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION_NAME: str = "medical_knowledge"
    
    # LLM Configuration (for chat)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-large"
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-20241022"
    
    # Gemini Configuration
    # API key should be set via environment variable (.env file)
    # For production, NEVER hardcode API keys in source code
    GEMINI_API_KEY: str = "AIzaSyAV7XTk9Znd4TfPzhNK3_CTsCNTiQ6NV0U"  # Load from environment variable GEMINI_API_KEY
    # Available models (see https://ai.google.dev/gemini-api/docs/models):
    # - gemini-2.5-flash (RECOMMENDED): Latest stable Flash, best price-performance, 1M token context
    # - gemini-2.5-pro: Most advanced, for complex reasoning
    # - gemini-1.5-flash: Stable, well-tested alternative
    # - gemini-2.0-flash: Stable version (avoid gemini-2.0-flash-exp - experimental, strict quotas)
    GEMINI_MODEL: str = "gemini-2.5-flash"  # Latest stable Flash model (best price-performance)
    GEMINI_EMBEDDING_MODEL: str = "models/embedding-001"
    
    # LLM Provider Selection (for oral boards simulation)
    LLM_PROVIDER: str = "gemini"  # Options: openai, anthropic, gemini
    LLM_MODEL: str = "gemini-2.5-flash"  # Primary model for examiner and judge (latest stable Flash)
    LLM_VALIDATION_MODEL: str = "gemini-2.5-flash"  # Validation model
    
    # Security Configuration
    SECRET_KEY: str = "change-this-secret-key-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Brevo (Sendinblue) Email Configuration
    BREVO_API_KEY: str = ""
    BREVO_SENDER_EMAIL: str = "noreply@medicalprep.com"
    BREVO_SENDER_NAME: str = "Medical Prep Platform"
    
    # OTP Configuration
    OTP_EXPIRY_MINUTES: int = 10
    OTP_LENGTH: int = 6
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3001"]
    
    # Feature Flags
    USE_AGENT_ARCHITECTURE: bool = False  # Enable agent-based implementation
    USE_LANGGRAPH_WORKFLOWS: bool = False  # Enable LangGraph workflows
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from string or list"""
        if isinstance(self.BACKEND_CORS_ORIGINS, str):
            try:
                return json.loads(self.BACKEND_CORS_ORIGINS)
            except json.JSONDecodeError:
                return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",")]
        return self.BACKEND_CORS_ORIGINS
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

