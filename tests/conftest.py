"""Pytest configuration and shared fixtures."""

import os
from pathlib import Path
from typing import Any, Generator
from unittest.mock import MagicMock

import pytest
from pydantic import BaseModel

from nexus3d.avatar.model_loader import Avatar, AvatarMetadata
from nexus3d.core.config import Settings, reset_settings


@pytest.fixture(autouse=True)
def reset_env() -> Generator[None, None, None]:
    """Reset environment variables and settings before each test."""
    reset_settings()
    yield
    reset_settings()


@pytest.fixture
def mock_settings() -> Settings:
    """Create mock settings for testing."""
    os.environ["OPENAI_API_KEY"] = "sk-test-key-123"
    os.environ["NEXUS3D_LOG_LEVEL"] = "DEBUG"
    os.environ["NEXUS3D_AVATAR_PATH"] = "tests/fixtures/test.glb"
    return Settings()


@pytest.fixture
def mock_avatar() -> Avatar:
    """Create mock avatar for testing."""
    mock_model = MagicMock()
    mock_model.nodes = []
    mock_model.animations = []

    metadata = AvatarMetadata(
        name="test_avatar",
        format="glb",
        node_count=0,
        has_animations=False,
    )

    return Avatar(path=Path("test.glb"), model=mock_model, metadata=metadata)


@pytest.fixture
def sample_avatar_path(tmp_path: Path) -> Path:
    """Create a temporary avatar file path."""
    avatar_file = tmp_path / "character.glb"
    avatar_file.touch()
    return avatar_file
