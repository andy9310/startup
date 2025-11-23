from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # trado/
class LLMSettings(BaseSettings):
    """
    Base configuration that automatically reads from .env file.
    """
    # General LLM Config
    LLM_PROVIDER: str = Field(default="openai", description="Either 'openai' or 'azure'")
    LLM_MODEL: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    
    # OpenAI Specific
    OPENAI_API_KEY: str | None = Field(
        default=None,
        alias="TRADO_OPENAI_API_KEY",
    )
    
    # Azure Specific
    AZURE_OPENAI_API_KEY: str | None = None
    AZURE_OPENAI_ENDPOINT: str | None = None
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"

    # Configuration to load .env file automatically
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"), 
        env_file_encoding="utf-8",
        extra="ignore"  # Ignore extra keys in .env
    )

# Create a singleton instance to be imported elsewhere
settings = LLMSettings()
print("DEBUG BASE_DIR:", BASE_DIR)
print("DEBUG ENV FILE EXISTS:", (BASE_DIR / ".env").exists())
print("DEBUG OPENAI KEY? settings.OPENAI_API_KEY is", bool(settings.OPENAI_API_KEY))