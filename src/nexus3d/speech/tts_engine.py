"""Text-to-speech engine using pyttsx3."""

import asyncio
from concurrent.futures import ThreadPoolExecutor

import pyttsx3

from nexus3d.core.config import get_settings
from nexus3d.core.exceptions import SpeechSynthesisError
from nexus3d.core.logger import get_logger
from nexus3d.speech.base import SpeechEngine

logger = get_logger(__name__)


class TTSEngine(SpeechEngine):
    """
    Text-to-speech engine using pyttsx3.

    This engine provides cross-platform text-to-speech synthesis
    with configurable voice properties.

    Attributes:
        engine: pyttsx3 engine instance.
        rate: Speech rate (words per minute).
        volume: Speech volume (0.0 to 1.0).
    """

    def __init__(
        self, rate: int | None = None, volume: float | None = None, voice: str | None = None
    ) -> None:
        """
        Initialize TTS engine.

        Args:
            rate: Speech rate (uses settings if not provided).
            volume: Speech volume (uses settings if not provided).
            voice: Voice name or ID (uses default if not provided).
        """
        settings = get_settings()
        self.rate = rate or settings.tts_rate
        self.volume = volume or settings.tts_volume
        self.voice = voice

        try:
            self.engine = pyttsx3.init()
            self._configure_engine()
            logger.info("TTS engine initialized", rate=self.rate, volume=self.volume)
        except Exception as e:
            logger.error("Failed to initialize TTS engine", error=str(e))
            raise SpeechSynthesisError(f"TTS initialization failed: {e}") from e

        # Thread pool for blocking TTS operations
        self._executor = ThreadPoolExecutor(max_workers=1)

    def _configure_engine(self) -> None:
        """Configure engine properties."""
        try:
            self.engine.setProperty("rate", self.rate)
            self.engine.setProperty("volume", self.volume)

            if self.voice:
                voices = self.engine.getProperty("voices")
                for v in voices:
                    if self.voice.lower() in v.name.lower():
                        self.engine.setProperty("voice", v.id)
                        logger.debug("Voice set", voice=v.name)
                        break

        except Exception as e:
            logger.error("Failed to configure TTS engine", error=str(e))

    async def speak(self, text: str) -> None:
        """
        Convert text to speech and play it asynchronously.

        Args:
            text: Text to convert to speech.

        Raises:
            SpeechSynthesisError: If speech synthesis fails.

        Example:
            >>> tts = TTSEngine()
            >>> await tts.speak("Hello, how are you?")
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for speech")
            return

        try:
            logger.debug("Speaking text", text_length=len(text))

            # Run blocking TTS in thread pool
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(self._executor, self._speak_sync, text)

            logger.info("Speech completed", text_length=len(text))

        except Exception as e:
            logger.error("Speech synthesis failed", error=str(e))
            raise SpeechSynthesisError(f"Failed to speak text: {e}") from e

    def _speak_sync(self, text: str) -> None:
        """
        Synchronous speech synthesis (runs in thread).

        Args:
            text: Text to speak.
        """
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error("Sync speech failed", error=str(e))
            raise

    def set_voice_properties(
        self, rate: int | None = None, volume: float | None = None
    ) -> None:
        """
        Set voice properties.

        Args:
            rate: Speech rate (words per minute).
            volume: Speech volume (0.0 to 1.0).

        Example:
            >>> tts = TTSEngine()
            >>> tts.set_voice_properties(rate=200, volume=0.8)
        """
        try:
            if rate is not None:
                self.rate = rate
                self.engine.setProperty("rate", rate)
                logger.debug("Speech rate updated", rate=rate)

            if volume is not None:
                self.volume = max(0.0, min(1.0, volume))  # Clamp to [0, 1]
                self.engine.setProperty("volume", self.volume)
                logger.debug("Speech volume updated", volume=self.volume)

        except Exception as e:
            logger.error("Failed to set voice properties", error=str(e))

    def stop(self) -> None:
        """
        Stop current speech playback.

        Example:
            >>> tts.stop()
        """
        try:
            self.engine.stop()
            logger.debug("Speech stopped")
        except Exception as e:
            logger.error("Failed to stop speech", error=str(e))

    def list_voices(self) -> list[dict[str, str]]:
        """
        List available voices.

        Returns:
            List of voice dictionaries with 'id' and 'name' keys.

        Example:
            >>> tts = TTSEngine()
            >>> voices = tts.list_voices()
            >>> for voice in voices:
            ...     print(voice['name'])
        """
        try:
            voices = self.engine.getProperty("voices")
            return [{"id": v.id, "name": v.name} for v in voices]
        except Exception as e:
            logger.error("Failed to list voices", error=str(e))
            return []

    def __del__(self) -> None:
        """Cleanup resources."""
        try:
            if hasattr(self, "_executor"):
                self._executor.shutdown(wait=False)
        except Exception:
            pass
