# Contributing to Nexus3D

Thank you for your interest in contributing to Nexus3D! 🎉

This document provides guidelines for contributing to the project. By participating, you agree to abide by these guidelines.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Submitting Changes](#submitting-changes)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)

---

## Code of Conduct

This project adheres to a code of conduct that all contributors are expected to follow:

- Be respectful and inclusive
- Welcome newcomers and help them get started
- Focus on what is best for the community
- Show empathy towards other community members

---

## How Can I Contribute?

### Types of Contributions

- 🐛 **Bug Fixes**: Fix issues and improve stability
- ✨ **New Features**: Add new capabilities
- 📝 **Documentation**: Improve docs, add examples
- 🎨 **UI/UX**: Enhance CLI or web interface
- 🧪 **Tests**: Add or improve test coverage
- ⚡ **Performance**: Optimize code
- 🌐 **Translations**: Add multi-language support

### Good First Issues

Look for issues labeled `good-first-issue` for beginner-friendly tasks.

---

## Development Setup

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recommended)
- Git
- OpenAI API key (for testing)

### Setup Steps

```bash
# 1. Fork the repository on GitHub

# 2. Clone your fork
git clone https://github.com/YOUR-USERNAME/nexus3d.git
cd nexus3d

# 3. Add upstream remote
git remote add upstream https://github.com/ruslanmv/nexus3d.git

# 4. Install development dependencies
make install-dev

# 5. Copy environment configuration
cp .env.example .env
# Edit .env and add your OpenAI API key

# 6. Run tests to verify setup
make test
```

---

## Coding Standards

### Code Style

We use strict linting and formatting tools:

- **ruff**: For linting and formatting
- **mypy**: For type checking
- **pytest**: For testing

### Before Submitting

**Always run quality checks:**

```bash
# Run all checks
make audit

# Or individually
make format      # Auto-format code
make lint        # Check code quality
make type-check  # Verify type hints
make test        # Run test suite
```

### Type Hints

**All code must be 100% type-hinted:**

```python
# ✅ Good
def process_message(text: str, max_length: int = 100) -> str:
    return text[:max_length]

# ❌ Bad
def process_message(text, max_length=100):
    return text[:max_length]
```

### Docstrings

**Use Google-style docstrings:**

```python
def calculate_sentiment(text: str) -> float:
    """
    Calculate sentiment score for text.

    Args:
        text: Input text to analyze.

    Returns:
        Sentiment score between -1.0 and 1.0.

    Raises:
        ValueError: If text is empty.

    Example:
        >>> score = calculate_sentiment("I love this!")
        >>> print(score)
        0.95
    """
    ...
```

### Code Organization

- Keep functions small and focused (< 50 lines)
- Use meaningful variable names
- Avoid deep nesting (max 3 levels)
- One class per file (unless tightly related)
- Group imports: stdlib, third-party, local

### Async Code

**Prefer async/await for I/O operations:**

```python
# ✅ Good
async def fetch_data(url: str) -> dict[str, any]:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

# ❌ Bad (blocking)
def fetch_data(url: str) -> dict[str, any]:
    response = requests.get(url)
    return response.json()
```

---

## Submitting Changes

### Branch Naming

Use descriptive branch names:

- `feature/add-voice-cloning`
- `fix/lip-sync-timing`
- `docs/api-examples`
- `refactor/avatar-loader`

### Commit Messages

Follow conventional commits:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting, missing semi-colons, etc.
- `refactor`: Code restructuring
- `perf`: Performance improvement
- `test`: Adding tests
- `chore`: Maintenance

**Examples:**

```bash
feat(ai): add streaming response support

fix(avatar): correct lip sync timing issue

docs(readme): add Docker deployment section

test(sentiment): add emotion detection tests
```

### Pull Request Process

1. **Update your fork:**
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

2. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes:**
   - Write code
   - Add tests
   - Update documentation

4. **Verify quality:**
   ```bash
   make audit
   ```

5. **Commit your changes:**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

6. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create Pull Request:**
   - Go to GitHub
   - Click "New Pull Request"
   - Fill in the template
   - Link any related issues

### PR Guidelines

- **One feature per PR**: Keep PRs focused
- **Add tests**: New code should have tests
- **Update docs**: Document new features
- **Pass CI checks**: All tests must pass
- **Get review**: Wait for maintainer review

---

## Reporting Bugs

### Before Reporting

1. **Search existing issues** to avoid duplicates
2. **Try latest version** to see if bug is fixed
3. **Verify it's reproducible** with minimal example

### Bug Report Template

```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Run command '...'
2. See error

**Expected behavior**
What you expected to happen.

**Environment:**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.11.5]
- Nexus3D version: [e.g., 0.1.0]

**Additional context**
Add any other context about the problem.
```

---

## Feature Requests

We love new ideas! For feature requests:

1. **Check existing issues** for similar requests
2. **Describe the use case** clearly
3. **Explain the benefit** to users
4. **Provide examples** if possible

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
A clear description of the problem.

**Describe the solution you'd like**
What you want to happen.

**Describe alternatives you've considered**
Other solutions you've thought about.

**Additional context**
Any other context or screenshots.
```

---

## Testing

### Writing Tests

- Place tests in `tests/` directory
- Mirror source structure
- Use descriptive test names
- Aim for >80% coverage

**Example:**

```python
# tests/test_avatar.py
import pytest
from nexus3d.avatar import AvatarLoader

class TestAvatarLoader:
    """Test suite for AvatarLoader."""

    def test_load_valid_model(self, sample_avatar_path):
        """Test loading a valid avatar model."""
        avatar = AvatarLoader.load(sample_avatar_path)
        assert avatar is not None
        assert avatar.metadata.name == "sample"

    def test_load_invalid_format(self):
        """Test loading invalid format raises error."""
        with pytest.raises(InvalidModelFormatError):
            AvatarLoader.load("model.txt")
```

### Running Tests

```bash
# All tests
make test

# Specific file
pytest tests/test_avatar.py

# With coverage
pytest --cov=nexus3d tests/

# Verbose
pytest -v tests/
```

---

## Questions?

- 💬 Open a [Discussion](https://github.com/ruslanmv/nexus3d/discussions)
- 📧 Email: contact@ruslanmv.com
- 🐛 File an [Issue](https://github.com/ruslanmv/nexus3d/issues)

---

## Recognition

Contributors will be:

- Listed in CHANGELOG
- Mentioned in release notes
- Added to contributors list

Thank you for making Nexus3D better! 🚀
