.PHONY: help install install-dev test lint format clean docker-build docker-up docker-down

help:
	@echo "Stream Health Monitor - Make targets"
	@echo ""
	@echo "  install       Install production dependencies"
	@echo "  install-dev   Install development dependencies"
	@echo "  test          Run tests with coverage"
	@echo "  lint          Run linting (flake8)"
	@echo "  format        Format code with black and isort"
	@echo "  clean         Remove build artifacts and cache"
	@echo "  docker-build  Build Docker image"
	@echo "  docker-up     Start Docker Compose stack"
	@echo "  docker-down   Stop Docker Compose stack"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

test:
	pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

lint:
	flake8 src/ tests/ --max-line-length=120

format:
	black src/ tests/
	isort src/ tests/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache htmlcov .coverage

docker-build:
	docker build -t stream-health-monitor:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down
