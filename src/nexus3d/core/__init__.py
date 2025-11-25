"""Core modules for Nexus3D framework."""

from nexus3d.core.config import Settings
from nexus3d.core.exceptions import (
    AIEngineError,
    AnimationError,
    AvatarLoadError,
    ConfigurationError,
    Nexus3DError,
    SpeechSynthesisError,
)
from nexus3d.core.logger import get_logger, setup_logging

__all__ = [
    "Settings",
    "Nexus3DError",
    "ConfigurationError",
    "AIEngineError",
    "AvatarLoadError",
    "AnimationError",
    "SpeechSynthesisError",
    "get_logger",
    "setup_logging",
]
