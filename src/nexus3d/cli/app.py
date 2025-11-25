"""Main CLI application using Typer and Rich."""

import asyncio
from pathlib import Path

import typer
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt
from rich.table import Table

from nexus3d import __version__
from nexus3d.ai.openai_engine import OpenAIEngine
from nexus3d.ai.sentiment import SentimentAnalyzer
from nexus3d.avatar.animator import AnimationController
from nexus3d.avatar.lip_sync import LipSyncController
from nexus3d.avatar.model_loader import AvatarLoader
from nexus3d.core.config import get_settings
from nexus3d.core.logger import get_logger, setup_logging
from nexus3d.speech.tts_engine import TTSEngine

# Initialize CLI app
app = typer.Typer(
    name="nexus3d",
    help="⚡ Production-grade AI-powered 3D Avatar Framework",
    add_completion=False,
)

console = Console()
logger = get_logger(__name__)


def version_callback(value: bool) -> None:
    """Display version and exit."""
    if value:
        console.print(f"[bold cyan]Nexus3D[/bold cyan] version [green]{__version__}[/green]")
        raise typer.Exit()


def display_banner() -> None:
    """Display application banner."""
    banner = """
    ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗██████╗ ██████╗
    ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝╚════██╗██╔══██╗
    ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗ █████╔╝██║  ██║
    ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║ ╚═══██╗██║  ██║
    ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║██████╔╝██████╔╝
    ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═════╝ ╚═════╝
    """
    console.print(f"[bold cyan]{banner}[/bold cyan]")
    console.print(
        "[dim]AI-Powered 3D Avatar Framework with Real-time Animations[/dim]\n"
    )


@app.command()
def chat(
    model_path: str = typer.Option(
        "models/character.glb", "--model", "-m", help="Path to 3D avatar model"
    ),
    enable_tts: bool = typer.Option(True, "--tts/--no-tts", help="Enable text-to-speech"),
    enable_sentiment: bool = typer.Option(
        True, "--sentiment/--no-sentiment", help="Enable sentiment analysis"
    ),
    log_level: str = typer.Option("INFO", "--log-level", "-l", help="Logging level"),
) -> None:
    """
    Start an interactive chat session with the 3D avatar.

    This command launches an interactive chatbot with real-time animations,
    emotions, and optional text-to-speech.
    """
    display_banner()
    setup_logging(log_level=log_level)

    console.print("[bold green]Starting Interactive Chat Session[/bold green]\n")

    # Show configuration
    config_table = Table(title="Configuration", box=box.ROUNDED)
    config_table.add_column("Setting", style="cyan")
    config_table.add_column("Value", style="green")
    config_table.add_row("Avatar Model", model_path)
    config_table.add_row("Text-to-Speech", "Enabled" if enable_tts else "Disabled")
    config_table.add_row("Sentiment Analysis", "Enabled" if enable_sentiment else "Disabled")
    console.print(config_table)
    console.print()

    # Run async chat
    asyncio.run(_chat_session(model_path, enable_tts, enable_sentiment))


async def _chat_session(model_path: str, enable_tts: bool, enable_sentiment: bool) -> None:
    """
    Async chat session handler.

    Args:
        model_path: Path to avatar model.
        enable_tts: Whether to enable TTS.
        enable_sentiment: Whether to enable sentiment analysis.
    """
    try:
        # Initialize components with progress indicator
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Initializing AI engine...", total=None)
            ai_engine = OpenAIEngine()

            progress.update(task, description="[cyan]Loading avatar model...")
            # Note: Avatar loading is optional for demo
            avatar = None
            animator = None
            lip_sync = None

            if Path(model_path).exists():
                avatar = AvatarLoader.load(model_path)
                animator = AnimationController(avatar)
                lip_sync = LipSyncController(avatar)

            progress.update(task, description="[cyan]Setting up speech engine...")
            tts_engine = TTSEngine() if enable_tts else None

            progress.update(task, description="[cyan]Loading sentiment analyzer...")
            sentiment_analyzer = SentimentAnalyzer() if enable_sentiment else None

            progress.update(task, description="[green]Ready!")

        console.print("\n[bold green]✓ All systems ready![/bold green]\n")
        console.print("[dim]Type 'exit' or 'quit' to end the session[/dim]\n")

        # Chat loop
        while True:
            # Get user input
            user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")

            if user_input.lower() in ["exit", "quit", "bye"]:
                console.print("\n[bold yellow]Goodbye! 👋[/bold yellow]")
                break

            # Generate response
            with console.status("[bold green]Thinking...[/bold green]"):
                response = await ai_engine.generate_response(user_input)

            # Analyze sentiment
            emotion = None
            if sentiment_analyzer:
                sentiment_result = sentiment_analyzer.analyze(response)
                emotion = sentiment_result.emotion
                console.print(
                    f"[dim]Emotion: {emotion.value} ({sentiment_result.label}, "
                    f"{sentiment_result.score:.2f})[/dim]"
                )

            # Apply animation
            if animator and emotion:
                animation_type = animator.get_recommended_animation(emotion.value)
                animator.apply_animation(animation_type)
                console.print(f"[dim]Animation: {animation_type.value}[/dim]")

            # Display response
            console.print(
                Panel(response, title="[bold magenta]Nexus3D[/bold magenta]", border_style="magenta")
            )

            # Text-to-speech
            if tts_engine:
                await tts_engine.speak(response)

            # Lip sync (if avatar loaded)
            if lip_sync:
                await lip_sync.animate_speech(response)

    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]Session interrupted[/bold yellow]")
    except Exception as e:
        console.print(f"\n[bold red]Error: {e}[/bold red]")
        logger.error("Chat session failed", error=str(e))


@app.command()
def demo() -> None:
    """
    Run a quick demo without requiring a 3D model.

    This command demonstrates the AI and sentiment analysis capabilities
    without needing a 3D avatar model file.
    """
    display_banner()
    setup_logging(log_level="INFO")

    console.print("[bold green]Running Nexus3D Demo[/bold green]\n")
    console.print("[dim]This demo showcases AI and sentiment analysis[/dim]\n")

    asyncio.run(_demo_session())


async def _demo_session() -> None:
    """Demo session without 3D model."""
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Initializing...", total=None)
            ai_engine = OpenAIEngine()
            sentiment_analyzer = SentimentAnalyzer()
            progress.update(task, description="[green]Ready!")

        console.print("\n[bold green]✓ Demo ready![/bold green]\n")

        demo_prompts = [
            "Tell me something interesting about AI!",
            "What makes you happy?",
            "Can you help me with a problem?",
        ]

        for prompt in demo_prompts:
            console.print(f"\n[bold cyan]Demo Input:[/bold cyan] {prompt}")

            with console.status("[bold green]Thinking...[/bold green]"):
                response = await ai_engine.generate_response(prompt)

            sentiment_result = sentiment_analyzer.analyze(response)

            console.print(
                Panel(
                    response,
                    title=f"[bold magenta]Response (Emotion: {sentiment_result.emotion.value})[/bold magenta]",
                    border_style="magenta",
                )
            )

        console.print("\n[bold green]✓ Demo completed![/bold green]")

    except Exception as e:
        console.print(f"\n[bold red]Demo failed: {e}[/bold red]")


@app.command()
def info() -> None:
    """Display system information and configuration."""
    display_banner()

    settings = get_settings()

    info_table = Table(title="System Information", box=box.DOUBLE_EDGE)
    info_table.add_column("Property", style="cyan", no_wrap=True)
    info_table.add_column("Value", style="green")

    info_table.add_row("Version", __version__)
    info_table.add_row("OpenAI Model", settings.openai_model)
    info_table.add_row("Log Level", settings.log_level)
    info_table.add_row("Sentiment Model", settings.sentiment_model)
    info_table.add_row("TTS Enabled", str(settings.tts_enabled))
    info_table.add_row("Animation FPS", str(settings.animation_fps))
    info_table.add_row("Async Enabled", str(settings.async_enabled))

    console.print(info_table)


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Server host"),
    port: int = typer.Option(8000, "--port", "-p", help="Server port"),
    debug: bool = typer.Option(False, "--debug", help="Enable debug mode"),
) -> None:
    """
    Start the web server for browser-based 3D avatar interaction.

    This launches a Flask web server that provides a browser interface
    for interacting with the 3D avatar.
    """
    from nexus3d.web.server import create_app

    display_banner()
    console.print(f"[bold green]Starting web server on {host}:{port}[/bold green]\n")

    app = create_app()
    app.run(host=host, port=port, debug=debug)


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v", callback=version_callback, help="Show version"
    ),
) -> None:
    """Nexus3D - AI-Powered 3D Avatar Framework."""
    pass


if __name__ == "__main__":
    app()
