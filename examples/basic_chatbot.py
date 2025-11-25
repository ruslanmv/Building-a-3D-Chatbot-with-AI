"""
Basic Chatbot Example

This example demonstrates a simple chatbot using Nexus3D
without 3D avatar visualization.

Usage:
    python examples/basic_chatbot.py
"""

import asyncio

from nexus3d.ai import ConversationHistory, MessageRole, OpenAIEngine
from nexus3d.core.logger import get_logger, setup_logging

# Setup logging
setup_logging(log_level="INFO")
logger = get_logger(__name__)


async def main() -> None:
    """Run basic chatbot example."""
    print("\n" + "=" * 60)
    print("  Nexus3D - Basic Chatbot Example")
    print("=" * 60)
    print("\nType 'quit' or 'exit' to end the conversation.\n")

    # Initialize AI engine
    engine = OpenAIEngine()
    logger.info("AI engine initialized")

    # Create conversation history
    history = ConversationHistory()

    # Add system message to set personality
    history.add_message(
        MessageRole.SYSTEM,
        "You are a friendly and helpful AI assistant. "
        "Keep responses concise and engaging.",
    )

    # Main conversation loop
    while True:
        # Get user input
        try:
            user_input = input("\n🧑 You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nGoodbye! 👋")
            break

        # Check for exit commands
        if user_input.lower() in ["quit", "exit", "bye"]:
            print("\nGoodbye! 👋")
            break

        if not user_input:
            continue

        # Add user message to history
        history.add_message(MessageRole.USER, user_input)

        # Generate response
        try:
            print("\n🤖 Assistant: ", end="", flush=True)

            # Use streaming for better UX
            async for chunk in engine.generate_response_stream(user_input, history):
                print(chunk, end="", flush=True)

            print()  # New line after response

            # Get full response for history (in production, accumulate chunks)
            full_response = await engine.generate_response(user_input, history)
            history.add_message(MessageRole.ASSISTANT, full_response)

        except Exception as e:
            logger.error("Failed to generate response", error=str(e))
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
