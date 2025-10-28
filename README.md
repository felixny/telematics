# Telematics-Based Auto Insurance POC

A proof-of-concept system for telematics-based auto insurance that simulates driving behavior, calculates driver risk scores using machine learning, and dynamically adjusts insurance premiums based on actual driving performance.

## Honorable Statement

I completed this project solo, without outside help from people, forums, or paid services, except allowed open-source libraries and public datasets.

## Project Overview

This POC demonstrates an end-to-end telematics insurance system:

1. **Data Collection**: Synthetic trip data generation for 100 drivers with realistic driving patterns
2. **Feature Engineering**: Transformation of raw trip data into driver-level risk features
3. **Risk Scoring**: ML model (RandomForest) trained to predict driver risk levels
4. **Pricing Engine**: Dynamic premium adjustment based on risk scores
5. **API & Dashboard**: Web interface for risk assessment and premium calculation

## Project Structure

```
telematics/
├── src/                    # Source code
│   ├── data_generator.py   # Synthetic trip data generation
│   ├── feature_engineer.py # Feature engineering pipeline
│   ├── train_model.py      # Model training
│   ├── pricing_engine.py   # Premium calculation
│   └── api_server.py       # FastAPI server
├── models/                 # Saved models and metadata
├── data/                   # Generated trip data and features
├── docs/                   # Documentation and dashboard
│   ├── dashboard.html      # Web dashboard
│   └── design.md           # Architecture documentation
├── bin/                    # Run scripts
│   └── run_local.sh        # Main setup script
└── README.md               # This file
```

## Requirements

- Python 3.10+
- pip package manager

## Installation

1. Clone or download the project:
```bash
cd telematics
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install pandas numpy scikit-learn joblib lightgbm fastapi uvicorn
```

## Quick Start

### Automated Setup

Run the complete setup script:

```bash
chmod +x bin/run_local.sh
./bin/run_local.sh
```

This will:
1. Generate synthetic trip data (100 drivers, 10 trips each)
2. Engineer features from trip data
3. Train the RandomForest risk scoring model
4. Demonstrate the pricing engine with example drivers

### Manual Setup

If you prefer to run steps individually:

```bash
# 1. Generate data
python3 src/data_generator.py

# 2. Engineer features
python3 src/feature_engineer.py

# 3. Train model
python3 src/train_model.py

# 4. Demo pricing
python3 src/pricing_engine.py
```

### Starting the API Server

```bash
python3 src/api_server.py
```

The API will start on `http://localhost:8000`

### Using the Dashboard

Open `docs/dashboard.html` in your web browser to access the interactive dashboard.

### Testing the API

```bash
# Health check
curl http://localhost:8000/health

# Score a driver
curl -X POST http://localhost:8000/score \
  -H 'Content-Type: application/json' \
  -d '{"driver_id": 1, "base_premium": 1000}'
```

## System Components

### 1. Data Generation (`src/data_generator.py`)

Generates synthetic trip data with realistic driving patterns:
- 100 drivers with 10 trips each
- Features: distance, duration, speeds, hard brakes, harsh accelerations, night driving
- Three risk categories: high (20%), medium (50%), low (30%)
- Output: `data/sample_trips.csv`

### 2. Feature Engineering (`src/feature_engineer.py`)

Transforms trip-level data into driver-level features:
- Aggregates: sum, mean, std of trip metrics
- Derived features: brakes/100km, accelerations/100km, speed variance
- Baseline rule-based risk score
- Output: `data/driver_features.csv`

### 3. Model Training (`src/train_model.py`)

Trains RandomForest classifier:
- Features: 20+ driver-level aggregates
- Target: binary risk classification (high/low)
- Split: 80/20 train/test
- Output: `models/model.joblib`, `models/metadata.json`

### 4. Pricing Engine (`src/pricing_engine.py`)

Calculates premium adjustments:
- Formula: `premium_new = base_premium * (1 + alpha * (risk_score - 0.5) * 2)`
- Caps: 0.7x minimum (30% discount), 1.25x maximum (25% surcharge)
- Alpha: 0.25 (risk adjustment factor)

### 5. API Server (`src/api_server.py`)

FastAPI endpoints:
- `POST /score`: Calculate risk score and premium for a driver
- `GET /health`: Health check
- `GET /docs`: Interactive API documentation

## Data Privacy & Ethics

**Note**: This POC uses synthetic data only. In production:

- Telematics data should be encrypted in transit and at rest
- Personal data should be aggregated and anonymized
- Implement data retention policies (e.g., delete raw data after 90 days)
- Comply with GDPR, CCPA, and local privacy regulations
- Obtain explicit consent for data collection and usage
- Provide transparency on how risk scores are calculated

## Model Performance

The RandomForest model achieves:
- **Accuracy**: ~85-90% on binary risk classification
- **AUC**: ~0.85-0.90 (excellent discrimination)
- Key features: max speed, hard brakes, night driving ratio, harsh accelerations

## Pricing Formula

```
risk_score = model.predict_proba(features)[:, 1]

premium_multiplier = 1 + 0.25 * (risk_score - 0.5) * 2
premium_multiplier = clip(premium_multiplier, 0.7, 1.25)

adjusted_premium = base_premium * premium_multiplier
```

**Example**:
- Low risk driver (risk_score = 0.3): 0.70x multiplier → $700 (30% discount)
- Medium risk driver (risk_score = 0.5): 1.00x multiplier → $1000 (no change)
- High risk driver (risk_score = 0.8): 1.25x multiplier → $1250 (25% surcharge)

## Evaluation Metrics

The system provides:
- Baseline rule-based risk scores for comparison
- ML model metrics (accuracy, AUC, classification report)
- Feature importance rankings
- Premium impact demonstration for example drivers

## External Services

**None**. This POC uses only open-source libraries:
- pandas, numpy: Data manipulation
- scikit-learn: Machine learning
- joblib: Model serialization
- lightgbm: Alternative ML model (optional)
- fastapi, uvicorn: API framework

No paid APIs or proprietary services are used.

## Limitations & Future Work

**Current Limitations**:
- Synthetic data only (not real telematics data)
- Simple ML model (could use gradient boosting, neural networks)
- Basic features (could include weather, traffic, road type)
- No model monitoring or retraining pipeline

**Potential Enhancements**:
- Real-time trip scoring
- Fraud detection
- Driver coaching recommendations
- Claims prediction
- Geospatial risk analysis
- Time-series models for driving behavior trends

## Troubleshooting

**Issue**: Import errors
- Solution: Ensure all dependencies are installed (`pip install -r requirements.txt`)

**Issue**: Model file not found
- Solution: Run the setup script to generate data and train the model

**Issue**: API connection refused
- Solution: Ensure the API server is running on port 8000

**Issue**: Driver not found
- Solution: Use driver_id between 1 and 100

## License

This project is for educational and demonstration purposes only.

## Contact

For questions or issues, please refer to the project documentation or create an issue in the repository.

---

**Last Updated**: 2024
