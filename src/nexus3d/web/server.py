"""Flask web server for browser-based avatar interaction."""

import asyncio
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

from nexus3d import __version__
from nexus3d.ai.openai_engine import OpenAIEngine
from nexus3d.ai.sentiment import SentimentAnalyzer
from nexus3d.core.config import get_settings
from nexus3d.core.logger import get_logger, setup_logging

logger = get_logger(__name__)


def create_app() -> Flask:
    """
    Create and configure Flask application.

    Returns:
        Configured Flask app.
    """
    app = Flask(__name__, template_folder="templates", static_folder="static")
    CORS(app)

    # Setup logging
    setup_logging()

    # Initialize AI components
    settings = get_settings()
    ai_engine = OpenAIEngine()
    sentiment_analyzer = SentimentAnalyzer()

    logger.info("Flask app created", version=__version__)

    @app.route("/")
    def index() -> str:
        """Render main page."""
        return render_template("index.html", version=__version__)

    @app.route("/health")
    def health() -> tuple[dict[str, str], int]:
        """
        Health check endpoint.

        Returns:
            Health status JSON.
        """
        return jsonify({"status": "healthy", "version": __version__}), 200

    @app.route("/api/chat", methods=["POST"])
    def chat() -> tuple[dict[str, str | dict[str, str | float]], int]:
        """
        Chat endpoint for message processing.

        Expected JSON body:
            {
                "message": "user message text"
            }

        Returns:
            JSON response with AI reply and sentiment analysis.
        """
        try:
            data = request.get_json()
            if not data or "message" not in data:
                return jsonify({"error": "Message field required"}), 400

            user_message = data["message"]
            logger.info("Chat request received", message_length=len(user_message))

            # Generate response (run async code in sync context)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                response = loop.run_until_complete(ai_engine.generate_response(user_message))
            finally:
                loop.close()

            # Analyze sentiment
            sentiment_result = sentiment_analyzer.analyze(response)

            result = {
                "response": response,
                "sentiment": {
                    "label": sentiment_result.label,
                    "score": sentiment_result.score,
                    "emotion": sentiment_result.emotion.value,
                },
                "animation": sentiment_analyzer.get_animation_for_emotion(
                    sentiment_result.emotion
                ),
            }

            logger.info("Chat response generated", emotion=sentiment_result.emotion.value)
            return jsonify(result), 200

        except Exception as e:
            logger.error("Chat endpoint error", error=str(e))
            return jsonify({"error": str(e)}), 500

    @app.route("/api/info")
    def info() -> tuple[dict[str, str | int | bool], int]:
        """
        Get system information.

        Returns:
            System configuration JSON.
        """
        return (
            jsonify(
                {
                    "version": __version__,
                    "model": settings.openai_model,
                    "sentiment_model": settings.sentiment_model,
                    "tts_enabled": settings.tts_enabled,
                    "animation_fps": settings.animation_fps,
                }
            ),
            200,
        )

    return app


if __name__ == "__main__":
    app = create_app()
    settings = get_settings()
    app.run(host=settings.host, port=settings.port, debug=settings.debug)
