# Multi-stage build for telematics insurance POC

# Stage 1: Build stage
FROM python:3.9-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime stage
FROM python:3.9-slim

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /root/.local /root/.local

# Copy project files
COPY requirements.txt .
COPY src/ ./src/
COPY bin/ ./bin/
COPY data/ ./data/
COPY models/ ./models/

# Make bin scripts executable
RUN chmod +x bin/*.sh

# Set environment variables
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONPATH=/app

# Create necessary directories
RUN mkdir -p data models docs

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# Create setup script
RUN echo '#!/bin/bash\n\
set -e\n\
echo "🚀 Setting up Telematics Insurance POC..."\n\
if [ ! -f "data/sample_trips.csv" ]; then\n\
    echo "Generating data..."\n\
    python src/data_generator.py\n\
fi\n\
if [ ! -f "data/driver_features.csv" ]; then\n\
    echo "Engineering features..."\n\
    python src/feature_engineer.py\n\
fi\n\
if [ ! -f "models/model.joblib" ]; then\n\
    echo "Training model..."\n\
    python src/train_model.py\n\
fi\n\
echo "✅ Setup complete!"\n\
exec python src/api_server.py' > /app/docker/start.sh && chmod +x /app/docker/start.sh

# Default command - run setup if needed, then start API server
CMD ["/app/docker/start.sh"]

