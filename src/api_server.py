"""
FastAPI server for telematics insurance risk scoring.
Provides API endpoint for driver risk assessment and premium calculation.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import pandas as pd
import numpy as np
import sys
import os

# Add src directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from pricing_engine import PricingEngine

app = FastAPI(title="Telematics Insurance API", version="1.0.0")

# Add CORS middleware to allow cross-origin requests from the dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

@app.options("/{full_path:path}")
async def options_handler(full_path: str):
    """Handle OPTIONS requests for CORS preflight."""
    return {"message": "OK"}

# Initialize pricing engine
try:
    # Get the project root directory (parent of src)
    project_root = os.path.dirname(current_dir)
    engine = PricingEngine(
        model_path=os.path.join(project_root, 'models/model.joblib'), 
        metadata_path=os.path.join(project_root, 'models/metadata.json')
    )
except Exception as e:
    print(f"Warning: Could not load pricing engine: {e}")
    engine = None


class ScoreRequest(BaseModel):
    """Request model for risk scoring."""
    driver_id: int
    base_premium: float


class ScoreResponse(BaseModel):
    """Response model for risk scoring."""
    driver_id: int
    risk_score: float
    base_premium: float
    premium_new: float
    premium_delta: float
    premium_delta_pct: float
    premium_multiplier: float


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Telematics Insurance Risk Scoring API",
        "version": "1.0.0",
        "endpoints": {
            "POST /score": "Calculate risk score and premium for a driver",
            "GET /trips/{driver_id}": "Get recent trips for a driver",
            "GET /health": "Health check",
            "GET /docs": "API documentation"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy" if engine is not None else "unhealthy",
        "model_loaded": engine is not None
    }


@app.get("/trips/{driver_id}")
async def get_driver_trips(driver_id: int, limit: int = 10):
    """
    Get recent trips for a driver.
    
    Args:
        driver_id: Driver ID
        limit: Maximum number of trips to return (default: 10)
        
    Returns:
        List of trip records
    """
    try:
        # Load trip data
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        df_trips = pd.read_csv(os.path.join(project_root, 'data/sample_trips.csv'))
        
        # Filter by driver_id
        driver_trips = df_trips[df_trips['driver_id'] == driver_id].head(limit)
        
        if driver_trips.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No trips found for driver {driver_id}"
            )
        
        # Convert to dict
        trips = driver_trips.to_dict('records')
        
        # Convert numpy types to native Python types for JSON serialization
        for trip in trips:
            for key, value in trip.items():
                if pd.isna(value):
                    trip[key] = None
                elif isinstance(value, (np.integer, np.floating)):
                    trip[key] = float(value)
                elif isinstance(value, np.bool_):
                    trip[key] = bool(value)
        
        return {
            "driver_id": driver_id,
            "trip_count": len(trips),
            "trips": trips
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/score", response_model=ScoreResponse)
async def calculate_score(request: ScoreRequest):
    """
    Calculate risk score and premium adjustment for a driver.
    
    Args:
        request: ScoreRequest with driver_id and base_premium
        
    Returns:
        ScoreResponse with risk score and premium details
    """
    if engine is None:
        raise HTTPException(status_code=500, detail="Pricing engine not loaded")
    
    try:
        # Load driver features
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        df_features = pd.read_csv(os.path.join(project_root, 'data/driver_features.csv'))
        
        # Find driver
        driver_row = df_features[df_features['driver_id'] == request.driver_id]
        
        if driver_row.empty:
            raise HTTPException(
                status_code=404, 
                detail=f"Driver {request.driver_id} not found"
            )
        
        driver = driver_row.iloc[0]
        driver_features = driver.to_dict()
        
        # Predict risk score
        risk_score = engine.predict_risk_score(driver_features)
        
        # Calculate premium
        result = engine.calculate_premium(request.base_premium, risk_score)
        
        return ScoreResponse(
            driver_id=request.driver_id,
            risk_score=risk_score,
            base_premium=result['base_premium'],
            premium_new=result['premium_new'],
            premium_delta=result['premium_delta'],
            premium_delta_pct=result['premium_delta_pct'],
            premium_multiplier=result['premium_multiplier']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
