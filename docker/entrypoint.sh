#!/bin/bash
set -e

echo "🚀 Telematics Insurance POC - Docker Entrypoint"
echo "=============================================="

# Check if data and models already exist
if [ -f "/app/data/sample_trips.csv" ] && [ -f "/app/models/model.joblib" ]; then
    echo "✅ Data and models already exist"
    echo "   Starting API server..."
else
    echo "⚠️  Data or models not found"
    echo "   Please run the setup script first"
fi

# Start the API server
exec python /app/src/api_server.py

