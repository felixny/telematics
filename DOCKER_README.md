# Docker Setup for Telematics Insurance POC

This guide explains how to run the telematics insurance POC using Docker.

## Prerequisites

- Docker installed ([Install Docker](https://docs.docker.com/get-docker/))
- Docker Compose (usually comes with Docker Desktop)

## Quick Start

### 1. Build and Run with Docker Compose

```bash
# Build and start the container
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

The API will be available at `http://localhost:8000`

### 2. Access the API

```bash
# Health check
curl http://localhost:8000/health

# Calculate risk for driver 1
curl -X POST http://localhost:8000/score \
  -H 'Content-Type: application/json' \
  -d '{"driver_id": 1, "base_premium": 1000}'

# Get trips for driver 1
curl http://localhost:8000/trips/1
```

### 3. Open Dashboard

Since the dashboard is a local HTML file, you have two options:

**Option A**: Serve it locally
```bash
# In your host machine, open the dashboard
open docs/dashboard.html
```

**Option B**: Serve it from the container
We can add nginx later if needed, but for now, Option A is simplest.

### 4. Stop the Container

```bash
# Stop and remove containers
docker-compose down

# Stop, remove, and delete volumes (removes data)
docker-compose down -v
```

## Alternative: Manual Docker Commands

If you prefer not to use docker-compose:

### Build the Image

```bash
docker build -t telematics-insurance .
```

### Run the Container

```bash
docker run -d \
  --name telematics-api \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  telematics-insurance
```

### View Logs

```bash
docker logs telematics-api

# Follow logs
docker logs -f telematics-api
```

### Execute Commands in Container

```bash
# Get a shell in the container
docker exec -it telematics-api bash

# Run Python commands
docker exec -it telematics-api python3 src/data_generator.py
```

## Setup Workflow

### First Time Setup

If you're building from scratch, you need to generate the data and train the model first:

```bash
# 1. Start container (will auto-generate data if needed)
docker-compose up -d

# 2. Generate data
docker exec telematics-api python src/data_generator.py

# 3. Engineer features
docker exec telematics-api python src/feature_engineer.py

# 4. Train model
docker exec telematics-api python src/train_model.py

# 5. Restart container
docker-compose restart
```

### Using Pre-Generated Data

If you already have data and models locally:

```bash
# Start container (will use existing data)
docker-compose up --build

# The API will start immediately if data exists
```

## Docker File Structure

```
.
├── Dockerfile              # Multi-stage build configuration
├── docker-compose.yml      # Docker Compose configuration
├── .dockerignore           # Files to exclude from build
├── docker/
│   └── entrypoint.sh      # Container entrypoint script
├── data/                   # Data directory (mounted as volume)
├── models/                 # Models directory (mounted as volume)
└── src/                    # Source code
```

## Volumes

The following directories are mounted as volumes:
- `./data` → `/app/data` - Trip data and features
- `./models` → `/app/models` - Trained models

This means your local data and models persist across container restarts.

## Troubleshooting

### Issue: "data or models not found"

**Solution**: Run the setup commands:
```bash
docker exec telematics-api python src/data_generator.py
docker exec telematics-api python src/feature_engineer.py
docker exec telematics-api python src/train_model.py
docker-compose restart
```

### Issue: Port 8000 already in use

**Solution**: Change the port in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Use port 8001 instead
```

### Issue: Container exits immediately

**Solution**: Check logs:
```bash
docker logs telematics-api
```

### Issue: Permission denied

**Solution**: Ensure script permissions:
```bash
chmod +x docker/entrypoint.sh
chmod +x bin/*.sh
```

## Development with Docker

### Rebuild After Code Changes

```bash
# Rebuild the image
docker-compose build

# Restart with new image
docker-compose up -d
```

### Run Individual Scripts

```bash
# Generate data
docker exec telematics-api python src/data_generator.py

# Engineer features
docker exec telematics-api python src/feature_engineer.py

# Train model
docker exec telematics-api python src/train_model.py

# Demo pricing
docker exec telematics-api python src/pricing_engine.py
```

## Production Considerations

For production deployment, you would:

1. **Add Nginx reverse proxy** for serving the dashboard
2. **Add environment variables** for configuration
3. **Add logging** to stdout/stderr
4. **Add monitoring** (Prometheus, Grafana)
5. **Add authentication** (JWT tokens)
6. **Use a managed database** (PostgreSQL) instead of CSV files
7. **Add health checks** more comprehensively
8. **Use Kubernetes** for orchestration

## Environment Variables

You can configure the API using environment variables:

```yaml
environment:
  - LOG_LEVEL=INFO
  - API_HOST=0.0.0.0
  - API_PORT=8000
```

## Network

The container exposes port 8000 to the host. The API is accessible at:
- `http://localhost:8000`
- `http://127.0.0.1:8000`

## Health Checks

The container includes a health check that runs every 30 seconds:
```bash
# Check container health
docker inspect --format='{{.State.Health.Status}}' telematics-api
```

## Clean Up

```bash
# Stop and remove containers
docker-compose down

# Remove images, containers, and volumes
docker-compose down -v --rmi all

# Remove unused Docker resources
docker system prune -a
```

## Next Steps

1. Build and run: `docker-compose up --build`
2. Test API: `curl http://localhost:8000/health`
3. Open dashboard: `open docs/dashboard.html`
4. Check logs: `docker logs telematics-api`

