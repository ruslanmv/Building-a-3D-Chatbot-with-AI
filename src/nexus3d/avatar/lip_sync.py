"""Lip synchronization for realistic speech animation."""

import re
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from nexus3d.avatar.model_loader import Avatar
from nexus3d.core.logger import get_logger

logger = get_logger(__name__)


class Phoneme(str, Enum):
    """
    Basic phoneme types for lip sync.

    Simplified phoneme set based on visemes (visual phonemes).
    """

    SILENT = "silent"
    A = "A"  # ah, open mouth
    E = "E"  # ee, wide smile
    I = "I"  # ih, slightly open
    O = "O"  # oh, rounded
    U = "U"  # oo, pursed lips
    M = "M"  # em, lips together
    F = "F"  # ef, teeth on lip
    TH = "TH"  # th, tongue visible


class PhonemeFrame(BaseModel):
    """
    Single phoneme frame for animation.

    Attributes:
        phoneme: Phoneme type.
        duration: Duration in seconds.
        intensity: Animation intensity (0.0 to 1.0).
    """

    phoneme: Phoneme
    duration: float = Field(gt=0.0)
    intensity: float = Field(default=1.0, ge=0.0, le=1.0)


class LipSyncController:
    """
    Controls lip synchronization for realistic speech animation.

    This controller analyzes text and generates phoneme sequences
    to animate the avatar's mouth during speech.

    Attributes:
        avatar: Avatar model to animate.
        phoneme_map: Mapping of characters/words to phonemes.
    """

    def __init__(self, avatar: Avatar) -> None:
        """
        Initialize lip sync controller.

        Args:
            avatar: Avatar model to animate.
        """
        self.avatar = avatar
        self.phoneme_map = self._create_phoneme_map()
        logger.info("Lip sync controller initialized")

    def _create_phoneme_map(self) -> dict[str, Phoneme]:
        """
        Create phoneme mapping for basic text-to-phoneme conversion.

        Returns:
            Dictionary mapping characters to phonemes.
        """
        return {
            "a": Phoneme.A,
            "e": Phoneme.E,
            "i": Phoneme.I,
            "o": Phoneme.O,
            "u": Phoneme.U,
            "m": Phoneme.M,
            "n": Phoneme.M,
            "p": Phoneme.M,
            "b": Phoneme.M,
            "f": Phoneme.F,
            "v": Phoneme.F,
            "th": Phoneme.TH,
        }

    def text_to_phonemes(self, text: str, duration: float = 0.1) -> list[PhonemeFrame]:
        """
        Convert text to phoneme sequence.

        This is a simplified phoneme extraction. For production use,
        consider using a proper phoneme library like CMU Pronouncing Dictionary.

        Args:
            text: Text to convert.
            duration: Duration per phoneme in seconds.

        Returns:
            List of phoneme frames.

        Example:
            >>> controller = LipSyncController(avatar)
            >>> phonemes = controller.text_to_phonemes("hello world")
            >>> print([p.phoneme for p in phonemes])
            [Phoneme.E, Phoneme.O, ...]
        """
        if not text or not text.strip():
            return [PhonemeFrame(phoneme=Phoneme.SILENT, duration=duration)]

        phoneme_frames: list[PhonemeFrame] = []
        text_clean = text.lower().strip()

        # Split into words
        words = re.findall(r"\w+", text_clean)

        for word in words:
            # Extract vowels and consonants
            for i, char in enumerate(word):
                if char in self.phoneme_map:
                    phoneme = self.phoneme_map[char]
                    # Vary intensity based on position
                    intensity = 1.0 if i == 0 else 0.8
                    phoneme_frames.append(
                        PhonemeFrame(phoneme=phoneme, duration=duration, intensity=intensity)
                    )

            # Add brief silence between words
            phoneme_frames.append(
                PhonemeFrame(phoneme=Phoneme.SILENT, duration=duration * 0.5, intensity=0.0)
            )

        logger.debug("Phonemes extracted", count=len(phoneme_frames), text_length=len(text))
        return phoneme_frames

    def apply_phoneme(self, phoneme: Phoneme, intensity: float = 1.0) -> None:
        """
        Apply a phoneme to the avatar's mouth.

        Args:
            phoneme: Phoneme to apply.
            intensity: Animation intensity (0.0 to 1.0).

        Example:
            >>> controller.apply_phoneme(Phoneme.A, intensity=0.8)
        """
        mouth_node = self.avatar.get_node("Mouth")
        if not mouth_node:
            logger.warning("Mouth node not found, cannot apply lip sync")
            return

        try:
            # Apply mouth shape based on phoneme
            if phoneme == Phoneme.A:
                self._set_mouth_shape(mouth_node, width=1.2, height=1.5, intensity=intensity)
            elif phoneme == Phoneme.E:
                self._set_mouth_shape(mouth_node, width=1.4, height=1.0, intensity=intensity)
            elif phoneme == Phoneme.I:
                self._set_mouth_shape(mouth_node, width=1.1, height=1.2, intensity=intensity)
            elif phoneme == Phoneme.O:
                self._set_mouth_shape(mouth_node, width=1.0, height=1.3, intensity=intensity)
            elif phoneme == Phoneme.U:
                self._set_mouth_shape(mouth_node, width=0.8, height=1.2, intensity=intensity)
            elif phoneme == Phoneme.M:
                self._set_mouth_shape(mouth_node, width=1.0, height=0.8, intensity=intensity)
            elif phoneme == Phoneme.F:
                self._set_mouth_shape(mouth_node, width=1.0, height=0.9, intensity=intensity)
            elif phoneme == Phoneme.SILENT:
                self._set_mouth_shape(mouth_node, width=1.0, height=1.0, intensity=0.0)

            logger.debug("Phoneme applied", phoneme=phoneme.value, intensity=intensity)

        except Exception as e:
            logger.error("Failed to apply phoneme", error=str(e), phoneme=phoneme.value)

    def _set_mouth_shape(
        self, mouth_node: Any, width: float, height: float, intensity: float
    ) -> None:
        """
        Set mouth shape using node transformations.

        Args:
            mouth_node: Mouth node object.
            width: Width scale factor.
            height: Height scale factor.
            intensity: Animation intensity.
        """
        if not hasattr(mouth_node, "scale"):
            return

        # Apply intensity to scale
        final_width = 1.0 + (width - 1.0) * intensity
        final_height = 1.0 + (height - 1.0) * intensity

        mouth_node.scale = [final_width, final_height, 1.0]

    async def animate_speech(self, text: str, duration_per_phoneme: float = 0.1) -> None:
        """
        Animate avatar speaking the given text.

        Args:
            text: Text to speak.
            duration_per_phoneme: Duration per phoneme in seconds.

        Example:
            >>> await controller.animate_speech("Hello world!")
        """
        import asyncio

        phoneme_frames = self.text_to_phonemes(text, duration_per_phoneme)

        logger.info("Starting speech animation", phoneme_count=len(phoneme_frames))

        for frame in phoneme_frames:
            self.apply_phoneme(frame.phoneme, frame.intensity)
            await asyncio.sleep(frame.duration)

        # Reset to neutral
        self.apply_phoneme(Phoneme.SILENT, intensity=0.0)
        logger.info("Speech animation completed")
