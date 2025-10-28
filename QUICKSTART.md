# Quick Start Guide

## Prerequisites
- Python 3.9+ installed
- Terminal/command prompt access

## Complete Setup (One Command)

Run this single command to set everything up:

```bash
cd /Users/felixynx/Documents/telematics
./bin/run_local.sh
```

This will:
1. ✅ Generate 1000 synthetic trips for 100 drivers
2. ✅ Engineer features from the trip data
3. ✅ Train the RandomForest risk scoring model
4. ✅ Demonstrate the pricing engine with 3 example drivers

## Start the API Server

In a new terminal window:

```bash
cd /Users/felixynx/Documents/telematics
python3 src/api_server.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

## Use the Dashboard

### Option 1: Open in Browser
```bash
open docs/dashboard.html
```

### Option 2: Visit Directly
Navigate to the file in your browser:
```
file:///Users/felixynx/Documents/telematics/docs/dashboard.html
```

## Test with API

### Test the API directly:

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

## Test with Dashboard

1. Enter Driver ID: `1` (any number 1-100)
2. Enter Base Premium: `1000` (or any amount)
3. Click "Calculate Risk & Premium"
4. View results and trip history

## Common Issues

### Issue: "Module not found"
**Solution**: Install dependencies
```bash
pip3 install -r requirements.txt
```

### Issue: "Permission denied" on run script
**Solution**: Make script executable
```bash
chmod +x bin/run_local.sh
```

### Issue: "API connection refused"
**Solution**: Make sure the API server is running
```bash
python3 src/api_server.py
```

### Issue: Dashboard shows "Error"
**Solution**: Check that API is running on port 8000
```bash
curl http://localhost:8000/health
```

## Project Structure

```
telematics/
├── src/                 # Source code
├── data/               # Generated data (created after step 1)
├── models/             # Trained model (created after step 1)
├── bin/                # Run scripts
├── docs/               # Dashboard and docs
└── README.md           # Full documentation
```

## Next Steps

- Read `README.md` for detailed documentation
- Check `docs/design.md` for architecture details
- Explore the API at `http://localhost:8000/docs` (Swagger UI)
