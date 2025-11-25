# ⚡ Nexus3D

<div align="center">

**Production-Grade AI-Powered 3D Avatar Framework**

*Bring your conversations to life with real-time animations, emotions, and lip-sync*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](https://opensource.org/licenses/Apache-2.0)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type checked: mypy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](http://mypy-lang.org/)

[Features](#-key-features) •
[Quick Start](#-quick-start) •
[Documentation](#-documentation) •
[Examples](#-examples) •
[Contributing](#-contributing)

</div>

---

## 🎯 The Vision

Imagine a world where AI doesn't just talk—it **performs**. Where every conversation comes alive with expressive 3D avatars that smile, frown, wave, and react with authentic emotions synchronized to every word.

**Nexus3D** transforms static chatbots into living, breathing digital personalities. Built from the ground up with production-grade architecture, this framework makes it trivially easy to create interactive 3D avatars powered by cutting-edge AI.

### Why Nexus3D?

- 🚀 **Production-Ready**: Not a toy project. Clean architecture, 100% type-hinted, fully tested.
- ⚡ **Blazing Fast**: Async-first design with \`uv\` for lightning-fast dependency resolution.
- 🎨 **Beautiful CLI**: Stunning terminal UI with \`Rich\` and \`Typer\`—because developers deserve nice things.
- 🧠 **AI-Powered**: OpenAI GPT integration with intelligent sentiment analysis and emotion detection.
- 🎭 **Real-time Animations**: Dynamic facial expressions, gestures, and lip-sync perfectly timed to speech.
- 🌐 **Web & Terminal**: Beautiful browser interface *and* powerful CLI—use what fits your workflow.
- 🐳 **Docker Ready**: Multi-stage optimized builds for instant deployment.
- 📦 **Zero Config**: Sensible defaults that just work. Customize when you need to.

---

## ✨ Key Features

### 🤖 AI Intelligence
- **OpenAI GPT Integration**: Async-first client with retry logic and rate limiting
- **Sentiment Analysis**: HuggingFace transformers for emotion detection
- **Conversation Memory**: Smart history management with context preservation
- **Streaming Responses**: Real-time streaming for immediate feedback

### 🎭 Avatar System
- **Multiple Formats**: Support for glTF/GLB and VRM models
- **Smart Animations**: Emotion-driven expressions (happy, sad, angry, surprised, fearful)
- **Lip Synchronization**: Text-to-phoneme conversion with realistic mouth movements
- **Gesture Library**: Wave, nod, shake head, and custom animations

### 🗣️ Speech Synthesis
- **Cross-Platform TTS**: Powered by pyttsx3 with voice customization
- **Async Speech**: Non-blocking speech synthesis
- **Volume & Rate Control**: Fine-tune voice properties

### 🌐 Web Interface
- **Modern UI**: Beautiful dark-themed interface with gradients and animations
- **Three.js Viewer**: Real-time 3D rendering in the browser
- **REST API**: Clean JSON API for chat and avatar control
- **Responsive Design**: Works on desktop, tablet, and mobile

---

## 🚀 Quick Start

### Installation

\`\`\`bash
# Clone the repository
git clone https://github.com/ruslanmv/nexus3d.git
cd nexus3d

# Install with uv (recommended - ultra-fast!)
uv pip install -e .

# Or use traditional pip
pip install -e .
\`\`\`

### Configuration

\`\`\`bash
# Copy example configuration
cp .env.example .env

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=sk-your-api-key-here
\`\`\`

### Run Your First Avatar

\`\`\`bash
# Interactive demo (no 3D model required!)
nexus3d demo

# Chat with a 3D avatar
nexus3d chat --model models/character.glb --tts

# Start beautiful web interface
nexus3d serve --port 8000
\`\`\`

Visit http://localhost:8000 to see your avatar in action!

---

## 💡 Examples

### CLI Chat

\`\`\`bash
# Simple chat
nexus3d chat

# With text-to-speech enabled
nexus3d chat --tts

# Custom model and sentiment analysis
nexus3d chat --model path/to/avatar.glb --sentiment
\`\`\`

### Python API

\`\`\`python
import asyncio
from nexus3d.ai import OpenAIEngine, SentimentAnalyzer
from nexus3d.avatar import AvatarLoader, AnimationController
from nexus3d.speech import TTSEngine

async def main():
    # Initialize components
    ai = OpenAIEngine()
    sentiment = SentimentAnalyzer()
    tts = TTSEngine()
    
    # Load avatar
    avatar = AvatarLoader.load("models/character.glb")
    animator = AnimationController(avatar)
    
    # Generate response
    response = await ai.generate_response("Hello! How are you?")
    
    # Detect emotion
    result = sentiment.analyze(response)
    
    # Apply animation based on emotion
    animation = animator.get_recommended_animation(result.emotion.value)
    animator.apply_animation(animation)
    
    # Speak with TTS
    await tts.speak(response)

asyncio.run(main())
\`\`\`

### Web API

\`\`\`bash
# Start server
nexus3d serve

# Send chat message
curl -X POST http://localhost:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -d '{"message": "Tell me a joke!"}'

# Response includes text, sentiment, and animation
{
  "response": "Why did the developer go broke? Because he used up all his cache!",
  "sentiment": {
    "label": "POSITIVE",
    "score": 0.89,
    "emotion": "happy"
  },
  "animation": "smile"
}
\`\`\`

---

## 🏗️ Architecture

\`\`\`
nexus3d/
├── src/nexus3d/
│   ├── ai/              # AI engine (OpenAI, sentiment)
│   ├── avatar/          # 3D models, animation, lip-sync
│   ├── speech/          # Text-to-speech
│   ├── cli/             # Beautiful CLI
│   ├── web/             # Flask + Three.js
│   └── core/            # Config, logging, exceptions
├── tests/               # Comprehensive test suite
└── examples/            # Usage examples
\`\`\`

---

## 🛠️ Development

### Setup

\`\`\`bash
# Install development dependencies
make install-dev

# Run all quality checks
make audit
\`\`\`

### Quality Tools

\`\`\`bash
make format      # Auto-format with ruff
make lint        # Lint with ruff
make type-check  # Type check with mypy
make test        # Run pytest suite
make security    # Security audit
\`\`\`

### Docker

\`\`\`bash
# Build optimized image
make docker-build

# Run container
make docker-run

# Or manually
docker build -t nexus3d .
docker run -p 8000:8000 --env-file .env nexus3d
\`\`\`

---

## 🤝 Contributing

We love contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Quick Start:**
1. Fork the repo
2. Create a feature branch
3. Make your changes
4. Run \`make audit\` to ensure quality
5. Submit a Pull Request

---

## 📄 License

Apache License 2.0 - see [LICENSE](LICENSE) file.

---

## 👨‍💻 Author

**Ruslan Magana**

- 🌐 Website: [ruslanmv.com](https://ruslanmv.com)
- 💼 GitHub: [@ruslanmv](https://github.com/ruslanmv)
- 📧 Email: contact@ruslanmv.com

---

## 🌟 Acknowledgments

- OpenAI for GPT API
- HuggingFace for transformers
- Three.js for 3D rendering
- Astral.sh for uv and ruff
- Python community

---

<div align="center">

**If you find Nexus3D useful, give it a ⭐️!**

Made with ❤️ by [Ruslan Magana](https://ruslanmv.com)

</div>
