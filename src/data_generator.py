"""
Synthetic trip data generator for telematics-based insurance POC.
Generates realistic driving behavior patterns for risk scoring.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json


def generate_gps_polyline(start_lat, start_lon, num_points=10):
    """Generate a simple GPS polyline for a trip."""
    points = []
    current_lat, current_lon = start_lat, start_lon
    for i in range(num_points):
        points.append({
            'lat': round(current_lat, 6),
            'lon': round(current_lon, 6)
        })
        current_lat += np.random.uniform(-0.01, 0.01)
        current_lon += np.random.uniform(-0.01, 0.01)
    return json.dumps(points)


def generate_driver_profile():
    """Generate a driver risk profile (high/medium/low risk)."""
    risk_type = np.random.choice(['high', 'medium', 'low'], p=[0.2, 0.5, 0.3])
    
    profiles = {
        'high': {
            'avg_speed_mu': 85, 'avg_speed_sigma': 15,
            'max_speed_mu': 130, 'max_speed_sigma': 20,
            'hard_brakes_per_100km': 8, 'harsh_accels_per_100km': 10,
            'night_ratio_mu': 0.4, 'night_ratio_sigma': 0.15
        },
        'medium': {
            'avg_speed_mu': 70, 'avg_speed_sigma': 12,
            'max_speed_mu': 105, 'max_speed_sigma': 15,
            'hard_brakes_per_100km': 4, 'harsh_accels_per_100km': 5,
            'night_ratio_mu': 0.25, 'night_ratio_sigma': 0.12
        },
        'low': {
            'avg_speed_mu': 60, 'avg_speed_sigma': 10,
            'max_speed_mu': 85, 'max_speed_sigma': 10,
            'hard_brakes_per_100km': 2, 'harsh_accels_per_100km': 2,
            'night_ratio_mu': 0.15, 'night_ratio_sigma': 0.08
        }
    }
    
    return profiles[risk_type], risk_type


def generate_single_trip(driver_id, trip_id, profile, risk_type):
    """Generate a single trip for a driver."""
    # Trip duration and distance
    duration_minutes = np.random.uniform(15, 90)  # 15-90 minutes
    duration_s = int(duration_minutes * 60)
    
    avg_speed = np.random.normal(profile['avg_speed_mu'], profile['avg_speed_sigma'])
    avg_speed = max(20, min(150, avg_speed))  # Cap at realistic values
    
    distance_km = (avg_speed * duration_minutes) / 60
    distance_km = max(5, distance_km)  # Minimum 5km
    
    # Max speed
    max_speed = np.random.normal(profile['max_speed_mu'], profile['max_speed_sigma'])
    max_speed = min(avg_speed * 1.5, max(avg_speed * 1.1, max_speed))
    max_speed = min(160, max_speed)  # Cap at 160 kph
    
    # Hard events
    hard_brakes = int(np.random.poisson(profile['hard_brakes_per_100km'] * distance_km / 100))
    harsh_accels = int(np.random.poisson(profile['harsh_accels_per_100km'] * distance_km / 100))
    
    # Night driving ratio
    night_ratio = np.random.normal(profile['night_ratio_mu'], profile['night_ratio_sigma'])
    night_ratio = max(0, min(1, night_ratio))
    
    # Start time (within last 30 days)
    days_ago = np.random.uniform(0, 30)
    start_time = datetime.now() - timedelta(days=days_ago, hours=np.random.uniform(0, 24))
    end_time = start_time + timedelta(seconds=duration_s)
    
    # GPS polyline (optional, randomly include)
    gps_polyline = None
    if np.random.random() > 0.3:  # 70% of trips have GPS data
        start_lat = np.random.uniform(37.0, 38.0)  # San Francisco area
        start_lon = np.random.uniform(-122.5, -121.5)
        gps_polyline = generate_gps_polyline(start_lat, start_lon)
    
    return {
        'driver_id': driver_id,
        'trip_id': trip_id,
        'start_time': start_time.isoformat(),
        'end_time': end_time.isoformat(),
        'distance_km': round(distance_km, 2),
        'duration_s': duration_s,
        'avg_speed_kph': round(avg_speed, 2),
        'max_speed_kph': round(max_speed, 2),
        'hard_brakes': hard_brakes,
        'harsh_accels': harsh_accels,
        'night_ratio': round(night_ratio, 3),
        'gps_polyline': gps_polyline
    }


def generate_dataset(num_drivers=100, trips_per_driver=10):
    """Generate complete dataset."""
    trips = []
    
    for driver_id in range(1, num_drivers + 1):
        profile, risk_type = generate_driver_profile()
        
        for trip_num in range(1, trips_per_driver + 1):
            trip = generate_single_trip(driver_id, f"{driver_id}_{trip_num}", profile, risk_type)
            trips.append(trip)
    
    df = pd.DataFrame(trips)
    return df


if __name__ == '__main__':
    print("Generating synthetic trip data...")
    df = generate_dataset(num_drivers=100, trips_per_driver=10)
    
    # Save to CSV
    import os
    os.makedirs('data', exist_ok=True)
    output_path = 'data/sample_trips.csv'
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} trips for {df['driver_id'].nunique()} drivers")
    print(f"Data saved to {output_path}")
    
    # Save summary statistics
    summary = {
        'total_drivers': df['driver_id'].nunique(),
        'total_trips': len(df),
        'date_range': {
            'start': df['start_time'].min(),
            'end': df['start_time'].max()
        },
        'distance_stats': {
            'mean': float(df['distance_km'].mean()),
            'std': float(df['distance_km'].std())
        },
        'avg_speed_stats': {
            'mean': float(df['avg_speed_kph'].mean()),
            'std': float(df['avg_speed_kph'].std())
        }
    }
    
    print("\nDataset Summary:")
    print(json.dumps(summary, indent=2))
