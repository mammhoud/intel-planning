FROM python:3.10-slim

WORKDIR /app

# Install system dependencies including ripgrep (required by scripts)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ripgrep \
    && rm -rf /var/lib/apt/lists/*

# Copy package files
COPY pyproject.toml README.md ./
COPY src/intel_planning/ ./src/intel_planning/
COPY tests/ ./tests/

# Install package with dev dependencies
RUN pip install --no-cache-dir -e ".[dev]"

# Copy skill scripts
COPY scripts/ ./scripts/
COPY references/ ./references/
COPY examples/ ./examples/
COPY assets/ ./assets/
COPY mcp/ ./mcp/

# Run tests to verify installation
RUN pytest -q

# Default command shows help
CMD ["intel-planning", "--help"]
