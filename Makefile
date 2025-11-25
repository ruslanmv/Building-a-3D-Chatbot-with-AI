.PHONY: help install install-dev start start-web audit test clean format lint type-check security docker-build docker-run

# Colors for terminal output
BLUE := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
RESET := \033[0m

help: ## 📖 Show this help message
	@echo "$(BLUE)╔══════════════════════════════════════════════════════════════╗$(RESET)"
	@echo "$(BLUE)║$(RESET)  $(GREEN)Nexus3D - AI-Powered 3D Avatar Framework$(RESET)              $(BLUE)║$(RESET)"
	@echo "$(BLUE)╚══════════════════════════════════════════════════════════════╝$(RESET)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "$(BLUE)%-20s$(RESET) %s\n", $$1, $$2}'

install: ## 🚀 Install production dependencies using uv
	@echo "$(GREEN)Installing production dependencies...$(RESET)"
	uv pip install -e .

install-dev: ## 🛠️  Install development dependencies using uv
	@echo "$(GREEN)Installing development dependencies...$(RESET)"
	uv pip install -e ".[dev,web]"

start: ## ▶️  Start the Nexus3D CLI
	@echo "$(GREEN)Starting Nexus3D CLI...$(RESET)"
	nexus3d --help

start-web: ## 🌐 Start the web server
	@echo "$(GREEN)Starting Nexus3D web server...$(RESET)"
	nexus3d serve --host 0.0.0.0 --port 8000

chat: ## 💬 Start interactive chat session
	@echo "$(GREEN)Starting interactive chat...$(RESET)"
	nexus3d chat

demo: ## 🎭 Run demo with sample avatar
	@echo "$(GREEN)Running demo...$(RESET)"
	nexus3d demo

audit: format lint type-check security test ## 🔍 Run all quality checks

format: ## ✨ Format code with ruff
	@echo "$(YELLOW)Formatting code...$(RESET)"
	uv run ruff format src/ tests/
	uv run ruff check --fix src/ tests/

lint: ## 🔎 Lint code with ruff
	@echo "$(YELLOW)Linting code...$(RESET)"
	uv run ruff check src/ tests/

type-check: ## 🔬 Type check with mypy
	@echo "$(YELLOW)Type checking...$(RESET)"
	uv run mypy src/

security: ## 🔒 Run security checks
	@echo "$(YELLOW)Running security checks...$(RESET)"
	uv run ruff check --select S src/

test: ## 🧪 Run tests with pytest
	@echo "$(YELLOW)Running tests...$(RESET)"
	uv run pytest tests/ -v --cov=nexus3d --cov-report=term-missing

test-watch: ## 👀 Run tests in watch mode
	@echo "$(YELLOW)Running tests in watch mode...$(RESET)"
	uv run pytest-watch tests/

clean: ## 🧹 Clean up generated files
	@echo "$(RED)Cleaning up...$(RESET)"
	rm -rf build/ dist/ *.egg-info .pytest_cache .coverage htmlcov/ .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

docker-build: ## 🐳 Build Docker image
	@echo "$(GREEN)Building Docker image...$(RESET)"
	docker build -t nexus3d:latest .

docker-run: ## 🐳 Run Docker container
	@echo "$(GREEN)Running Docker container...$(RESET)"
	docker run -it --rm -p 8000:8000 --env-file .env nexus3d:latest

docker-clean: ## 🧹 Clean Docker images and containers
	@echo "$(RED)Cleaning Docker resources...$(RESET)"
	docker system prune -f

release: audit ## 📦 Create a release (runs audit first)
	@echo "$(GREEN)Creating release...$(RESET)"
	@echo "$(YELLOW)Version bump and tag manually, then push to trigger CI/CD$(RESET)"

deps-update: ## 📦 Update dependencies
	@echo "$(GREEN)Updating dependencies...$(RESET)"
	uv pip install --upgrade -e ".[dev,web]"

.DEFAULT_GOAL := help
