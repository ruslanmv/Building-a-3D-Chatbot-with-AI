"""Custom exceptions for Nexus3D framework."""


class Nexus3DError(Exception):
    """Base exception for all Nexus3D errors."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        """
        Initialize exception with message and optional details.

        Args:
            message: Error message.
            details: Optional dictionary with additional error context.
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self) -> str:
        """Return string representation of the error."""
        if self.details:
            details_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
            return f"{self.message} ({details_str})"
        return self.message


class ConfigurationError(Nexus3DError):
    """Raised when configuration is invalid or missing."""

    pass


class AIEngineError(Nexus3DError):
    """Raised when AI engine encounters an error."""

    pass


class AvatarLoadError(Nexus3DError):
    """Raised when avatar model cannot be loaded."""

    pass


class AnimationError(Nexus3DError):
    """Raised when animation processing fails."""

    pass


class SpeechSynthesisError(Nexus3DError):
    """Raised when speech synthesis fails."""

    pass


class ModelNotFoundError(AvatarLoadError):
    """Raised when avatar model file is not found."""

    pass


class InvalidModelFormatError(AvatarLoadError):
    """Raised when avatar model format is invalid."""

    pass


class APIConnectionError(AIEngineError):
    """Raised when API connection fails."""

    pass


class APIRateLimitError(AIEngineError):
    """Raised when API rate limit is exceeded."""

    pass
