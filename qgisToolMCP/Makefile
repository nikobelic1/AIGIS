.PHONY: help install install-all clean clean-all test lint format docs

# Default target
help:
	@echo "QGIS MCP Multi-Service Project"
	@echo "=============================="
	@echo ""
	@echo "Available targets:"
	@echo "  help           - Show this help message"
	@echo "  install        - Install a specific service (use SERVICE=name)"
	@echo "  install-all    - Install all services"
	@echo "  clean          - Clean build artifacts for a service (use SERVICE=name)"
	@echo "  clean-all      - Clean build artifacts for all services"
	@echo "  list-services  - List all available services"
	@echo "  run            - Run a specific service (use SERVICE=name)"
	@echo "  test           - Run tests for a service (use SERVICE=name)"
	@echo ""
	@echo "Examples:"
	@echo "  make install SERVICE=qgis-vector-geometry-buffer-mcp"
	@echo "  make run SERVICE=qgis-vector-geometry-buffer-mcp"
	@echo "  make install-all"

# List all services
list-services:
	@echo "Available services:"
	@ls -1 services/ | grep -E "^qgis-" | nl

# Install a specific service
install:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Error: SERVICE not specified. Use: make install SERVICE=<service-name>"; \
		exit 1; \
	fi
	@echo "Installing $(SERVICE)..."
	@cd services/$(SERVICE) && uv pip install -e .
	@echo "✓ $(SERVICE) installed successfully"

# Install all services
install-all:
	@echo "Installing all services..."
	@for service in services/qgis-*; do \
		echo "Installing $$(basename $$service)..."; \
		cd $$service && uv pip install -e . && cd ../..; \
	done
	@echo "✓ All services installed"

# Clean a specific service
clean:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Error: SERVICE not specified. Use: make clean SERVICE=<service-name>"; \
		exit 1; \
	fi
	@echo "Cleaning $(SERVICE)..."
	@cd services/$(SERVICE) && \
		rm -rf build/ dist/ *.egg-info .venv/ __pycache__/ && \
		find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@echo "✓ $(SERVICE) cleaned"

# Clean all services
clean-all:
	@echo "Cleaning all services..."
	@for service in services/qgis-*; do \
		echo "Cleaning $$(basename $$service)..."; \
		cd $$service && \
			rm -rf build/ dist/ *.egg-info .venv/ __pycache__/ && \
			find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true && \
			cd ../..; \
	done
	@echo "✓ All services cleaned"

# Run a specific service
run:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Error: SERVICE not specified. Use: make run SERVICE=<service-name>"; \
		exit 1; \
	fi
	@echo "Running $(SERVICE)..."
	@$(SERVICE)

# Test a specific service
test:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Error: SERVICE not specified. Use: make test SERVICE=<service-name>"; \
		exit 1; \
	fi
	@echo "Testing $(SERVICE)..."
	@cd services/$(SERVICE) && pytest

# Generate documentation
docs:
	@echo "Generating documentation..."
	@echo "Documentation location: PROJECT_TRANSFORMATION.md, MCP_SPLITTING_PLAN_v2.md"

# Check service status
status:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Checking all services..."; \
		for service in services/qgis-*; do \
			name=$$(basename $$service); \
			if [ -d "$$service/src" ]; then \
				echo "✓ $$name - Structure OK"; \
			else \
				echo "✗ $$name - Missing src/"; \
			fi; \
		done; \
	else \
		echo "Checking $(SERVICE)..."; \
		if [ -d "services/$(SERVICE)/src" ]; then \
			echo "✓ $(SERVICE) - Structure OK"; \
			echo "Files:"; \
			find services/$(SERVICE)/src -name "*.py" | head -10; \
		else \
			echo "✗ $(SERVICE) - Missing src/"; \
		fi; \
	fi

# Development setup
dev-setup:
	@echo "Setting up development environment..."
	@echo "Installing uv..."
	@curl -LsSf https://astral.sh/uv/install.sh | sh
	@echo "✓ Development environment ready"

# Regenerate services structure
regenerate:
	@echo "Regenerating services structure..."
	@python3 scripts/generate_services.py
	@echo "Redistributing documentation..."
	@python3 scripts/distribute_docs.py
	@echo "✓ Services regenerated"

# Validate service configuration
validate:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Error: SERVICE not specified. Use: make validate SERVICE=<service-name>"; \
		exit 1; \
	fi
	@echo "Validating $(SERVICE)..."; \
	service_dir="services/$(SERVICE)"; \
	echo "Checking structure:"; \
	[ -f "$$service_dir/pyproject.toml" ] && echo "  ✓ pyproject.toml" || echo "  ✗ pyproject.toml"; \
	[ -f "$$service_dir/README.md" ] && echo "  ✓ README.md" || echo "  ✗ README.md"; \
	[ -f "$$service_dir/.env.example" ] && echo "  ✓ .env.example" || echo "  ✗ .env.example"; \
	[ -d "$$service_dir/src" ] && echo "  ✓ src/" || echo "  ✗ src/"; \
	[ -d "$$service_dir/docs" ] && echo "  ✓ docs/" || echo "  ✗ docs/"
