"""Base classes and interfaces for AI engines."""

from abc import ABC, abstractmethod
from enum import Enum
from typing import AsyncIterator

from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """Message role in conversation."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class Message(BaseModel):
    """
    Conversation message.

    Attributes:
        role: Message role (system, user, or assistant).
        content: Message text content.
        metadata: Optional metadata dictionary.
    """

    role: MessageRole
    content: str = Field(min_length=1)
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)

    class Config:
        """Pydantic configuration."""

        use_enum_values = True


class ConversationHistory(BaseModel):
    """
    Conversation history manager.

    Attributes:
        messages: List of conversation messages.
        max_history: Maximum number of messages to retain.
    """

    messages: list[Message] = Field(default_factory=list)
    max_history: int = Field(default=50, ge=1)

    def add_message(self, role: MessageRole, content: str) -> None:
        """
        Add a message to history.

        Args:
            role: Message role.
            content: Message content.
        """
        self.messages.append(Message(role=role, content=content))
        if len(self.messages) > self.max_history:
            # Keep system messages and trim old user/assistant messages
            system_msgs = [m for m in self.messages if m.role == MessageRole.SYSTEM]
            other_msgs = [m for m in self.messages if m.role != MessageRole.SYSTEM]
            self.messages = system_msgs + other_msgs[-(self.max_history - len(system_msgs)) :]

    def get_messages_for_api(self) -> list[dict[str, str]]:
        """
        Get messages formatted for API calls.

        Returns:
            List of message dictionaries.
        """
        return [{"role": msg.role.value, "content": msg.content} for msg in self.messages]

    def clear(self) -> None:
        """Clear all messages except system messages."""
        self.messages = [m for m in self.messages if m.role == MessageRole.SYSTEM]


class AIEngine(ABC):
    """
    Abstract base class for AI engines.

    All AI engines must implement these methods to provide
    conversational intelligence.
    """

    @abstractmethod
    async def generate_response(
        self, prompt: str, conversation_history: ConversationHistory | None = None
    ) -> str:
        """
        Generate a response to the given prompt.

        Args:
            prompt: User input prompt.
            conversation_history: Optional conversation history.

        Returns:
            Generated response text.

        Raises:
            AIEngineError: If response generation fails.
        """
        pass

    @abstractmethod
    async def generate_response_stream(
        self, prompt: str, conversation_history: ConversationHistory | None = None
    ) -> AsyncIterator[str]:
        """
        Generate a streaming response to the given prompt.

        Args:
            prompt: User input prompt.
            conversation_history: Optional conversation history.

        Yields:
            Response text chunks.

        Raises:
            AIEngineError: If response generation fails.
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if the AI engine is healthy and responsive.

        Returns:
            True if healthy, False otherwise.
        """
        pass
