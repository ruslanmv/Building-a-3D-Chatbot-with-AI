"""Tests for AI engine."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from openai import OpenAIError, RateLimitError

from nexus3d.ai.base import ConversationHistory, Message, MessageRole
from nexus3d.ai.openai_engine import OpenAIEngine
from nexus3d.core.exceptions import APIConnectionError, APIRateLimitError, AIEngineError


class TestMessage:
    """Test suite for Message model."""

    def test_message_creation(self) -> None:
        """Test creating a message."""
        message = Message(role=MessageRole.USER, content="Hello")
        assert message.role == MessageRole.USER
        assert message.content == "Hello"
        assert message.metadata == {}

    def test_message_with_metadata(self) -> None:
        """Test creating a message with metadata."""
        message = Message(
            role=MessageRole.ASSISTANT,
            content="Hi there",
            metadata={"emotion": "happy", "confidence": 0.95},
        )
        assert message.metadata["emotion"] == "happy"
        assert message.metadata["confidence"] == 0.95


class TestConversationHistory:
    """Test suite for ConversationHistory."""

    def test_add_message(self) -> None:
        """Test adding messages to history."""
        history = ConversationHistory()
        history.add_message(MessageRole.USER, "Hello")
        history.add_message(MessageRole.ASSISTANT, "Hi there")

        assert len(history.messages) == 2
        assert history.messages[0].role == MessageRole.USER
        assert history.messages[1].role == MessageRole.ASSISTANT

    def test_max_history_limit(self) -> None:
        """Test that history respects max_history limit."""
        history = ConversationHistory(max_history=5)

        # Add 10 messages
        for i in range(10):
            role = MessageRole.USER if i % 2 == 0 else MessageRole.ASSISTANT
            history.add_message(role, f"Message {i}")

        assert len(history.messages) <= 5

    def test_get_messages_for_api(self) -> None:
        """Test getting messages formatted for API."""
        history = ConversationHistory()
        history.add_message(MessageRole.SYSTEM, "You are helpful")
        history.add_message(MessageRole.USER, "Hello")

        messages = history.get_messages_for_api()
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"

    def test_clear_preserves_system_messages(self) -> None:
        """Test that clear preserves system messages."""
        history = ConversationHistory()
        history.add_message(MessageRole.SYSTEM, "System prompt")
        history.add_message(MessageRole.USER, "Hello")
        history.add_message(MessageRole.ASSISTANT, "Hi")

        history.clear()

        assert len(history.messages) == 1
        assert history.messages[0].role == MessageRole.SYSTEM


class TestOpenAIEngine:
    """Test suite for OpenAIEngine."""

    @pytest.fixture
    def mock_openai_client(self) -> MagicMock:
        """Create mock OpenAI client."""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = "Test response"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]

        mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
        return mock_client

    @pytest.mark.asyncio
    async def test_generate_response_success(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test successful response generation."""
        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()
            response = await engine.generate_response("Hello")

            assert response == "Test response"
            mock_openai_client.chat.completions.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_response_with_history(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test response generation with conversation history."""
        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()
            history = ConversationHistory()
            history.add_message(MessageRole.USER, "Previous message")

            response = await engine.generate_response("New message", history)

            assert response == "Test response"

    @pytest.mark.asyncio
    async def test_generate_response_rate_limit_error(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test handling of rate limit errors."""
        mock_openai_client.chat.completions.create = AsyncMock(
            side_effect=RateLimitError("Rate limit exceeded", response=None, body=None)
        )

        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()

            with pytest.raises(APIRateLimitError) as exc_info:
                await engine.generate_response("Hello")

            assert "rate limit exceeded" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_generate_response_api_error(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test handling of general API errors."""
        mock_openai_client.chat.completions.create = AsyncMock(
            side_effect=OpenAIError("API error")
        )

        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()

            with pytest.raises(APIConnectionError):
                await engine.generate_response("Hello")

    @pytest.mark.asyncio
    async def test_generate_response_empty_choices(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test handling of empty response choices."""
        mock_response = MagicMock()
        mock_response.choices = []
        mock_openai_client.chat.completions.create = AsyncMock(return_value=mock_response)

        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()

            with pytest.raises(AIEngineError) as exc_info:
                await engine.generate_response("Hello")

            assert "No response generated" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_health_check_success(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test successful health check."""
        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()
            is_healthy = await engine.health_check()

            assert is_healthy is True

    @pytest.mark.asyncio
    async def test_health_check_failure(
        self, mock_settings: any, mock_openai_client: MagicMock
    ) -> None:
        """Test failed health check."""
        mock_openai_client.chat.completions.create = AsyncMock(side_effect=Exception("Error"))

        with patch("nexus3d.ai.openai_engine.AsyncOpenAI", return_value=mock_openai_client):
            engine = OpenAIEngine()
            is_healthy = await engine.health_check()

            assert is_healthy is False
