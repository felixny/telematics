#!/bin/bash

# Telematics Insurance POC - Local Run Script
# This script generates data, trains the model, and starts the API server

set -e  # Exit on any error

echo "=========================================="
echo "Telematics Insurance POC - Setup & Run"
echo "=========================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Python version:"
python3 --version
echo ""

# Navigate to project root
cd "$(dirname "$0")/.."

# Step 1: Generate synthetic trip data
echo "Step 1: Generating synthetic trip data..."
python3 src/data_generator.py
echo ""

# Step 2: Feature engineering
echo "Step 2: Engineering features..."
python3 src/feature_engineer.py
echo ""

# Step 3: Train model
echo "Step 3: Training risk scoring model..."
python3 src/train_model.py
echo ""

# Step 4: Demo pricing engine
echo "Step 4: Demonstrating pricing engine..."
python3 src/pricing_engine.py
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To start the API server, run:"
echo "  python3 src/api_server.py"
echo ""
echo "Then open the dashboard at:"
echo "  file://$(pwd)/docs/dashboard.html"
echo ""
echo "Or use the API directly:"
echo "  curl -X POST http://localhost:8000/score \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"driver_id\": 1, \"base_premium\": 1000}'"
echo ""
