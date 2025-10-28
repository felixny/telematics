# Quick Start with Docker

## 🚀 Get Running in 2 Minutes

```bash
# 1. Build and start (auto-generates data and models if needed)
docker-compose up --build

# 2. Wait for "✅ Setup complete!" message

# 3. Open dashboard
open docs/dashboard.html

# 4. Test API
curl http://localhost:8000/health
```

## That's it! 

The API is running at `http://localhost:8000`

## Common Commands

```bash
# View logs
docker logs telematics-api

# Stop
docker-compose down

# Restart
docker-compose restart

# Rebuild (after code changes)
docker-compose up --build
```

## Troubleshooting

### Server not responding?
```bash
# Check container status
docker ps

# Check logs
docker logs telematics-api

# Restart
docker-compose restart
```

### Need to regenerate data?
```bash
# Stop container
docker-compose down

# Remove data
rm -rf data/* models/*

# Start again (will regenerate)
docker-compose up --build
```

## More Info

See `DOCKER_README.md` for detailed documentation.

