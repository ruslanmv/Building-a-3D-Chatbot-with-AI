"""Sentiment and emotion analysis using HuggingFace transformers."""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field
from transformers import pipeline

from nexus3d.core.config import get_settings
from nexus3d.core.exceptions import AIEngineError
from nexus3d.core.logger import get_logger

logger = get_logger(__name__)


class EmotionType(str, Enum):
    """Detected emotion types."""

    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    SURPRISED = "surprised"
    FEARFUL = "fearful"


class SentimentResult(BaseModel):
    """
    Sentiment analysis result.

    Attributes:
        label: Sentiment label (POSITIVE, NEGATIVE, NEUTRAL).
        score: Confidence score (0.0 to 1.0).
        emotion: Detected emotion type.
    """

    label: str = Field(description="Sentiment label")
    score: float = Field(ge=0.0, le=1.0, description="Confidence score")
    emotion: EmotionType = Field(default=EmotionType.NEUTRAL, description="Detected emotion")

    @property
    def is_positive(self) -> bool:
        """Check if sentiment is positive."""
        return self.label.upper() == "POSITIVE"

    @property
    def is_negative(self) -> bool:
        """Check if sentiment is negative."""
        return self.label.upper() == "NEGATIVE"


class SentimentAnalyzer:
    """
    Sentiment and emotion analyzer using HuggingFace transformers.

    This analyzer uses pre-trained models to detect sentiment and emotions
    in text, enabling the avatar to respond with appropriate animations.

    Attributes:
        model_name: Name of the HuggingFace model.
        pipeline: HuggingFace sentiment analysis pipeline.
    """

    def __init__(self, model_name: str | None = None) -> None:
        """
        Initialize sentiment analyzer.

        Args:
            model_name: HuggingFace model name (uses settings if not provided).
        """
        settings = get_settings()
        self.model_name = model_name or settings.sentiment_model
        self._pipeline: Any | None = None
        logger.info("Sentiment analyzer initialized", model=self.model_name)

    @property
    def pipeline(self) -> Any:
        """
        Get or create sentiment analysis pipeline.

        Returns:
            HuggingFace pipeline instance.
        """
        if self._pipeline is None:
            try:
                logger.debug("Loading sentiment model", model=self.model_name)
                self._pipeline = pipeline("sentiment-analysis", model=self.model_name)
                logger.info("Sentiment model loaded successfully")
            except Exception as e:
                logger.error("Failed to load sentiment model", error=str(e))
                raise AIEngineError(f"Failed to load sentiment model: {e}") from e
        return self._pipeline

    def analyze(self, text: str) -> SentimentResult:
        """
        Analyze sentiment of text.

        Args:
            text: Text to analyze.

        Returns:
            Sentiment analysis result.

        Raises:
            AIEngineError: If sentiment analysis fails.

        Example:
            >>> analyzer = SentimentAnalyzer()
            >>> result = analyzer.analyze("I am so happy to see you!")
            >>> print(result.label, result.emotion)
            POSITIVE happy
        """
        if not text or not text.strip():
            return SentimentResult(
                label="NEUTRAL", score=1.0, emotion=EmotionType.NEUTRAL
            )

        try:
            logger.debug("Analyzing sentiment", text_length=len(text))
            result = self.pipeline(text[:512])[0]  # Limit text length

            # Map sentiment to emotion
            emotion = self._map_sentiment_to_emotion(text, result["label"], result["score"])

            return SentimentResult(
                label=result["label"], score=result["score"], emotion=emotion
            )

        except Exception as e:
            logger.error("Sentiment analysis failed", error=str(e))
            raise AIEngineError(f"Sentiment analysis failed: {e}") from e

    def _map_sentiment_to_emotion(
        self, text: str, label: str, score: float
    ) -> EmotionType:
        """
        Map sentiment to specific emotion based on keywords.

        Args:
            text: Original text.
            label: Sentiment label.
            score: Confidence score.

        Returns:
            Detected emotion type.
        """
        text_lower = text.lower()

        # High confidence positive emotions
        if label.upper() == "POSITIVE" and score > 0.8:
            if any(word in text_lower for word in ["happy", "joy", "excited", "wonderful"]):
                return EmotionType.HAPPY
            if any(word in text_lower for word in ["wow", "amazing", "incredible"]):
                return EmotionType.SURPRISED

        # High confidence negative emotions
        if label.upper() == "NEGATIVE" and score > 0.8:
            if any(word in text_lower for word in ["angry", "mad", "furious"]):
                return EmotionType.ANGRY
            if any(word in text_lower for word in ["sad", "depressed", "unhappy"]):
                return EmotionType.SAD
            if any(word in text_lower for word in ["scared", "afraid", "fear"]):
                return EmotionType.FEARFUL

        # Default based on label
        if label.upper() == "POSITIVE":
            return EmotionType.HAPPY
        elif label.upper() == "NEGATIVE":
            return EmotionType.SAD

        return EmotionType.NEUTRAL

    def get_animation_for_emotion(self, emotion: EmotionType) -> str:
        """
        Get recommended animation for an emotion.

        Args:
            emotion: Detected emotion.

        Returns:
            Animation name.

        Example:
            >>> analyzer = SentimentAnalyzer()
            >>> animation = analyzer.get_animation_for_emotion(EmotionType.HAPPY)
            >>> print(animation)
            smile
        """
        animation_map = {
            EmotionType.HAPPY: "smile",
            EmotionType.SAD: "frown",
            EmotionType.ANGRY: "angry_expression",
            EmotionType.SURPRISED: "surprised_expression",
            EmotionType.FEARFUL: "fearful_expression",
            EmotionType.NEUTRAL: "neutral",
        }
        return animation_map.get(emotion, "neutral")
