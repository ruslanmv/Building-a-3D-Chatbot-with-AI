"""Tests for configuration management."""

import os

import pytest
from pydantic import ValidationError

from nexus3d.core.config import Settings, get_settings, reset_settings


class TestSettings:
    """Test suite for Settings class."""

    def test_settings_with_valid_api_key(self) -> None:
        """Test settings initialization with valid API key."""
        os.environ["OPENAI_API_KEY"] = "sk-valid-key-123"
        settings = Settings()
        assert settings.openai_api_key == "sk-valid-key-123"
        assert settings.openai_model == "gpt-4"

    def test_settings_with_invalid_api_key(self) -> None:
        """Test settings validation with invalid API key."""
        os.environ["OPENAI_API_KEY"] = "invalid-key"
        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "Invalid OpenAI API key format" in str(exc_info.value)

    def test_settings_with_missing_api_key(self) -> None:
        """Test settings validation with missing API key."""
        os.environ.pop("OPENAI_API_KEY", None)
        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "OpenAI API key is required" in str(exc_info.value)

    def test_settings_custom_values(self) -> None:
        """Test settings with custom environment variables."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"
        os.environ["NEXUS3D_LOG_LEVEL"] = "DEBUG"
        os.environ["NEXUS3D_ANIMATION_FPS"] = "60"

        settings = Settings()
        assert settings.log_level == "DEBUG"
        assert settings.animation_fps == 60

    def test_settings_validation_ranges(self) -> None:
        """Test settings validation for numeric ranges."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"
        os.environ["NEXUS3D_OPENAI_MAX_TOKENS"] = "5000"

        with pytest.raises(ValidationError):
            Settings()  # Should fail because max_tokens > 4096

    def test_avatar_path_validation(self) -> None:
        """Test avatar path validation."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"
        os.environ["NEXUS3D_AVATAR_PATH"] = "model.txt"

        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "Avatar must be one of" in str(exc_info.value)

    def test_openai_config_property(self) -> None:
        """Test openai_config property."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"
        settings = Settings()

        config = settings.openai_config
        assert config["api_key"] == "sk-test-123"
        assert config["model"] == "gpt-4"
        assert "max_tokens" in config
        assert "temperature" in config

    def test_is_production_property(self) -> None:
        """Test is_production property."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"

        # Production mode
        os.environ["NEXUS3D_DEBUG"] = "false"
        os.environ["NEXUS3D_LOG_LEVEL"] = "INFO"
        settings = Settings()
        assert settings.is_production is True

        # Development mode
        os.environ["NEXUS3D_DEBUG"] = "true"
        reset_settings()
        settings = Settings()
        assert settings.is_production is False


class TestSettingsSingleton:
    """Test suite for settings singleton pattern."""

    def test_get_settings_returns_singleton(self) -> None:
        """Test that get_settings returns the same instance."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"

        settings1 = get_settings()
        settings2 = get_settings()

        assert settings1 is settings2

    def test_reset_settings(self) -> None:
        """Test that reset_settings clears the singleton."""
        os.environ["OPENAI_API_KEY"] = "sk-test-123"

        settings1 = get_settings()
        reset_settings()
        settings2 = get_settings()

        assert settings1 is not settings2
