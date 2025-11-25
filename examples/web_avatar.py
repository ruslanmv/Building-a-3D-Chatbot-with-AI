"""
Web Avatar Example

This example demonstrates running the Nexus3D web server
programmatically with custom configuration.

Usage:
    python examples/web_avatar.py
"""

from nexus3d.core.config import get_settings
from nexus3d.core.logger import setup_logging
from nexus3d.web.server import create_app


def main() -> None:
    """Run web server example."""
    # Setup logging
    setup_logging(log_level="INFO")

    # Get settings
    settings = get_settings()

    print("\n" + "=" * 60)
    print("  Nexus3D - Web Avatar Server")
    print("=" * 60)
    print(f"\n🌐 Server starting on http://{settings.host}:{settings.port}")
    print(f"📊 Model: {settings.openai_model}")
    print(f"🎭 Animation FPS: {settings.animation_fps}")
    print(f"🗣️  TTS Enabled: {settings.tts_enabled}")
    print("\nPress Ctrl+C to stop the server\n")

    # Create and run app
    app = create_app()

    try:
        app.run(
            host=settings.host,
            port=settings.port,
            debug=settings.debug,
        )
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped\n")


if __name__ == "__main__":
    main()
