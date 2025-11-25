"""Base interface for speech synthesis engines."""

from abc import ABC, abstractmethod


class SpeechEngine(ABC):
    """
    Abstract base class for speech synthesis engines.

    All speech engines must implement these methods to provide
    text-to-speech functionality.
    """

    @abstractmethod
    async def speak(self, text: str) -> None:
        """
        Convert text to speech and play it.

        Args:
            text: Text to convert to speech.

        Raises:
            SpeechSynthesisError: If speech synthesis fails.
        """
        pass

    @abstractmethod
    def set_voice_properties(
        self, rate: int | None = None, volume: float | None = None
    ) -> None:
        """
        Set voice properties.

        Args:
            rate: Speech rate (words per minute).
            volume: Speech volume (0.0 to 1.0).
        """
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop current speech playback."""
        pass
