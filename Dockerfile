# Use Python 3.13 slim image for smaller size
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml uv.lock* ./

# Install dependencies using pip (Cloud Run standard)
RUN pip install --no-cache-dir -e .

# Copy application code
COPY agent.py match_predictor.py app.py ./
COPY src/ ./src/

# Create .env file placeholder (will be overridden by Cloud Run secrets)
ENV GEMINI_API_KEY=""
ENV FOOTBALL_DATA_KEY=""
ENV PORT=8080

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

# Expose port
EXPOSE 8080

# Run the FastAPI app
CMD ["python", "app.py"]
