"""Configuration management using Pydantic V2."""

from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings with environment variable support.

    All settings can be overridden via environment variables with the
    NEXUS3D_ prefix (e.g., NEXUS3D_LOG_LEVEL=DEBUG).
    """

    model_config = SettingsConfigDict(
        env_prefix="NEXUS3D_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # OpenAI Configuration
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key for GPT models",
        validation_alias="OPENAI_API_KEY",
    )
    openai_model: str = Field(default="gpt-4", description="OpenAI model to use")
    openai_max_tokens: int = Field(
        default=150, ge=1, le=4096, description="Maximum tokens in response"
    )
    openai_temperature: float = Field(
        default=0.7, ge=0.0, le=2.0, description="Sampling temperature"
    )

    # Logging Configuration
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Logging level"
    )
    log_format: Literal["json", "console"] = Field(
        default="console", description="Log output format"
    )

    # Avatar Configuration
    avatar_path: Path = Field(
        default=Path("models/character.glb"), description="Path to 3D avatar model"
    )

    # Web Server Configuration
    host: str = Field(default="0.0.0.0", description="Server host address")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port")
    debug: bool = Field(default=False, description="Enable debug mode")

    # Text-to-Speech Configuration
    tts_enabled: bool = Field(default=True, description="Enable text-to-speech")
    tts_rate: int = Field(default=150, ge=50, le=300, description="Speech rate (words per minute)")
    tts_volume: float = Field(default=0.9, ge=0.0, le=1.0, description="Speech volume")

    # Animation Configuration
    animation_fps: int = Field(
        default=30, ge=1, le=144, description="Animation frames per second"
    )
    lip_sync_enabled: bool = Field(default=True, description="Enable lip synchronization")

    # Sentiment Analysis Configuration
    sentiment_model: str = Field(
        default="distilbert-base-uncased-finetuned-sst-2-english",
        description="HuggingFace sentiment model",
    )
    emotion_detection: bool = Field(default=True, description="Enable emotion detection")

    # Performance Configuration
    async_enabled: bool = Field(default=True, description="Enable async operations")
    cache_enabled: bool = Field(default=True, description="Enable response caching")
    cache_ttl: int = Field(default=3600, ge=0, description="Cache TTL in seconds")

    @field_validator("openai_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Validate that API key is provided when needed."""
        if not v:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable."
            )
        if not v.startswith("sk-"):
            raise ValueError("Invalid OpenAI API key format. Must start with 'sk-'")
        return v

    @field_validator("avatar_path")
    @classmethod
    def validate_avatar_path(cls, v: Path) -> Path:
        """Ensure avatar path has valid extension."""
        valid_extensions = {".glb", ".gltf", ".vrm"}
        if v.suffix.lower() not in valid_extensions:
            raise ValueError(
                f"Avatar must be one of {valid_extensions}, got {v.suffix}"
            )
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return not self.debug and self.log_level in ("INFO", "WARNING", "ERROR")

    @property
    def openai_config(self) -> dict[str, str | int | float]:
        """Get OpenAI client configuration."""
        return {
            "api_key": self.openai_api_key,
            "model": self.openai_model,
            "max_tokens": self.openai_max_tokens,
            "temperature": self.openai_temperature,
        }


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """
    Get or create global settings instance.

    Returns:
        Settings: Application settings instance.

    Example:
        >>> settings = get_settings()
        >>> print(settings.openai_model)
        gpt-4
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reset_settings() -> None:
    """Reset global settings instance (useful for testing)."""
    global _settings
    _settings = None
