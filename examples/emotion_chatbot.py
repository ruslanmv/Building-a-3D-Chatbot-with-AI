"""
Emotion-Aware Chatbot Example

This example demonstrates sentiment analysis and emotion detection
with visual feedback in the terminal.

Usage:
    python examples/emotion_chatbot.py
"""

import asyncio

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from nexus3d.ai import OpenAIEngine, SentimentAnalyzer
from nexus3d.core.logger import setup_logging

# Setup
console = Console()
setup_logging(log_level="INFO")


def get_emotion_emoji(emotion: str) -> str:
    """Get emoji for emotion type."""
    emoji_map = {
        "happy": "😊",
        "sad": "😢",
        "angry": "😠",
        "surprised": "😮",
        "fearful": "😨",
        "neutral": "😐",
    }
    return emoji_map.get(emotion, "😐")


async def main() -> None:
    """Run emotion-aware chatbot example."""
    console.print("\n[bold cyan]Nexus3D - Emotion-Aware Chatbot[/bold cyan]\n")
    console.print("[dim]Watch emotions change based on conversation![/dim]\n")

    # Initialize components
    ai_engine = OpenAIEngine()
    sentiment_analyzer = SentimentAnalyzer()

    console.print("[green]✓ AI engine ready[/green]")
    console.print("[green]✓ Sentiment analyzer loaded[/green]\n")

    # Sample conversations
    test_prompts = [
        "I'm so excited about this new project!",
        "I'm feeling a bit down today.",
        "This is absolutely amazing!",
        "I'm worried about the deadline.",
    ]

    for i, prompt in enumerate(test_prompts, 1):
        console.print(f"\n[bold]Test {i}/4[/bold]")
        console.print(f"[cyan]You:[/cyan] {prompt}")

        # Generate response
        with console.status("[bold green]Thinking..."):
            response = await ai_engine.generate_response(prompt)

        # Analyze sentiment
        result = sentiment_analyzer.analyze(response)

        # Get animation recommendation
        animation = sentiment_analyzer.get_animation_for_emotion(result.emotion)

        # Create results table
        table = Table(title="Analysis Results", show_header=True)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Sentiment", result.label)
        table.add_row("Confidence", f"{result.score:.2%}")
        table.add_row("Emotion", f"{get_emotion_emoji(result.emotion.value)} {result.emotion.value}")
        table.add_row("Animation", animation)

        console.print(table)

        # Display response
        emoji = get_emotion_emoji(result.emotion.value)
        console.print(
            Panel(
                response,
                title=f"[bold magenta]{emoji} Assistant Response[/bold magenta]",
                border_style="magenta",
            )
        )

        # Small delay between tests
        await asyncio.sleep(1)

    console.print("\n[bold green]✓ Demo completed![/bold green]\n")


if __name__ == "__main__":
    asyncio.run(main())
