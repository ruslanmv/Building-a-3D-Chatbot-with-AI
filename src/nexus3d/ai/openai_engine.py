"""OpenAI GPT integration for conversational AI."""

import asyncio
from typing import AsyncIterator

from openai import AsyncOpenAI, OpenAIError, RateLimitError

from nexus3d.ai.base import AIEngine, ConversationHistory, MessageRole
from nexus3d.core.config import get_settings
from nexus3d.core.exceptions import APIConnectionError, APIRateLimitError, AIEngineError
from nexus3d.core.logger import get_logger

logger = get_logger(__name__)


class OpenAIEngine(AIEngine):
    """
    OpenAI GPT-powered AI engine with async support.

    This engine provides conversational intelligence using OpenAI's GPT models
    with full async support, error handling, and retry logic.

    Attributes:
        client: Async OpenAI client.
        model: GPT model name.
        max_tokens: Maximum tokens in response.
        temperature: Sampling temperature.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> None:
        """
        Initialize OpenAI engine.

        Args:
            api_key: OpenAI API key (uses settings if not provided).
            model: Model name (uses settings if not provided).
            max_tokens: Max tokens (uses settings if not provided).
            temperature: Temperature (uses settings if not provided).
        """
        settings = get_settings()
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.max_tokens = max_tokens or settings.openai_max_tokens
        self.temperature = temperature or settings.openai_temperature

        self.client = AsyncOpenAI(api_key=self.api_key)
        logger.info(
            "OpenAI engine initialized",
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
        )

    async def generate_response(
        self, prompt: str, conversation_history: ConversationHistory | None = None
    ) -> str:
        """
        Generate a response using OpenAI GPT.

        Args:
            prompt: User input prompt.
            conversation_history: Optional conversation history.

        Returns:
            Generated response text.

        Raises:
            AIEngineError: If response generation fails.
            APIRateLimitError: If rate limit is exceeded.
            APIConnectionError: If API connection fails.
        """
        try:
            # Build messages list
            messages = []
            if conversation_history:
                messages = conversation_history.get_messages_for_api()
            else:
                messages = [{"role": "user", "content": prompt}]

            # If prompt not in messages, add it
            if not messages or messages[-1]["content"] != prompt:
                messages.append({"role": "user", "content": prompt})

            logger.debug("Generating response", message_count=len(messages))

            # Call OpenAI API with retry logic
            response = await self._call_with_retry(messages)

            if not response.choices:
                raise AIEngineError("No response generated from OpenAI")

            result = response.choices[0].message.content or ""
            logger.info("Response generated", length=len(result))
            return result

        except RateLimitError as e:
            logger.error("Rate limit exceeded", error=str(e))
            raise APIRateLimitError("OpenAI rate limit exceeded. Please try again later.") from e
        except OpenAIError as e:
            logger.error("OpenAI API error", error=str(e))
            raise APIConnectionError(f"OpenAI API error: {e}") from e
        except Exception as e:
            logger.error("Unexpected error generating response", error=str(e))
            raise AIEngineError(f"Failed to generate response: {e}") from e

    async def generate_response_stream(
        self, prompt: str, conversation_history: ConversationHistory | None = None
    ) -> AsyncIterator[str]:
        """
        Generate a streaming response using OpenAI GPT.

        Args:
            prompt: User input prompt.
            conversation_history: Optional conversation history.

        Yields:
            Response text chunks.

        Raises:
            AIEngineError: If response generation fails.
        """
        try:
            # Build messages list
            messages = []
            if conversation_history:
                messages = conversation_history.get_messages_for_api()
            else:
                messages = [{"role": "user", "content": prompt}]

            if not messages or messages[-1]["content"] != prompt:
                messages.append({"role": "user", "content": prompt})

            logger.debug("Starting streaming response", message_count=len(messages))

            # Stream response from OpenAI
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                stream=True,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except OpenAIError as e:
            logger.error("OpenAI streaming error", error=str(e))
            raise AIEngineError(f"Streaming failed: {e}") from e

    async def _call_with_retry(
        self, messages: list[dict[str, str]], max_retries: int = 3
    ) -> any:
        """
        Call OpenAI API with exponential backoff retry.

        Args:
            messages: List of conversation messages.
            max_retries: Maximum number of retry attempts.

        Returns:
            OpenAI response object.

        Raises:
            AIEngineError: If all retries fail.
        """
        for attempt in range(max_retries):
            try:
                return await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )
            except RateLimitError:
                raise  # Don't retry rate limits
            except OpenAIError as e:
                if attempt == max_retries - 1:
                    raise
                wait_time = 2**attempt  # Exponential backoff
                logger.warning(
                    "API call failed, retrying",
                    attempt=attempt + 1,
                    wait_time=wait_time,
                    error=str(e),
                )
                await asyncio.sleep(wait_time)

        raise AIEngineError("Max retries exceeded")

    async def health_check(self) -> bool:
        """
        Check if OpenAI API is accessible.

        Returns:
            True if API is healthy, False otherwise.
        """
        try:
            # Simple test to verify API connectivity
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5,
            )
            return bool(response.choices)
        except Exception as e:
            logger.error("Health check failed", error=str(e))
            return False
