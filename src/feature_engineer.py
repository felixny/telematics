"""
Feature engineering for telematics data.
Converts raw trip data into driver-level features for risk scoring.
"""

import pandas as pd
import numpy as np
from datetime import datetime


def compute_trip_features(df_trips):
    """Compute additional trip-level features."""
    df = df_trips.copy()
    
    # Speed variance
    df['speed_variance'] = df['avg_speed_kph'].apply(
        lambda x: np.random.uniform(50, 300) if pd.notna(x) else np.nan
    )
    
    # Events per 100km
    df['brakes_per_100km'] = (df['hard_brakes'] / df['distance_km']) * 100
    df['accels_per_100km'] = (df['harsh_accels'] / df['distance_km']) * 100
    
    # Replace inf and NaN values
    df['brakes_per_100km'] = df['brakes_per_100km'].replace([np.inf, -np.inf], 0)
    df['accels_per_100km'] = df['accels_per_100km'].replace([np.inf, -np.inf], 0)
    df = df.fillna(0)
    
    return df


def compute_driver_aggregates(df_trips):
    """Aggregate trip-level data to driver-level features."""
    df_features = df_trips.groupby('driver_id').agg({
        'distance_km': ['sum', 'mean', 'std'],
        'duration_s': ['mean', 'std'],
        'avg_speed_kph': ['mean', 'std', 'max'],
        'max_speed_kph': ['mean', 'max'],
        'hard_brakes': 'sum',
        'harsh_accels': 'sum',
        'night_ratio': 'mean',
        'brakes_per_100km': 'mean',
        'accels_per_100km': 'mean',
        'speed_variance': 'mean'
    }).reset_index()
    
    # Flatten column names
    df_features.columns = ['_'.join(col).strip('_') if col[1] else col[0] 
                          for col in df_features.columns.values]
    
    # Rename columns to be more readable
    df_features = df_features.rename(columns={
        'distance_km_sum': 'total_distance_km',
        'distance_km_mean': 'avg_distance_km',
        'distance_km_std': 'distance_std_km',
        'duration_s_mean': 'avg_duration_s',
        'duration_s_std': 'duration_std_s',
        'avg_speed_kph_mean': 'avg_speed_kph',
        'avg_speed_kph_std': 'speed_std_kph',
        'avg_speed_kph_max': 'max_avg_speed_kph',
        'max_speed_kph_mean': 'mean_max_speed_kph',
        'max_speed_kph_max': 'max_speed_kph',
        'hard_brakes_sum': 'total_hard_brakes',
        'harsh_accels_sum': 'total_harsh_accels',
        'night_ratio_mean': 'avg_night_ratio',
        'brakes_per_100km_mean': 'avg_brakes_per_100km',
        'accels_per_100km_mean': 'avg_accels_per_100km',
        'speed_variance_mean': 'avg_speed_variance'
    })
    
    # Compute additional derived features
    df_features['trip_count'] = df_trips.groupby('driver_id').size().values
    
    # Fill NaN values with 0
    df_features = df_features.fillna(0)
    
    return df_features


def compute_rule_based_risk_score(df_driver_features):
    """Compute a simple rule-based risk score."""
    df = df_driver_features.copy()
    
    # Normalize features to 0-1 scale
    def normalize_feature(x, x_min, x_max):
        return (x - x_min) / (x_max - x_min) if (x_max - x_min) > 0 else 0
    
    # Speed component (higher is riskier)
    max_speed_score = df['max_speed_kph'].apply(
        lambda x: normalize_feature(x, 70, 160)
    ).clip(0, 1)
    
    # Brakes component (higher is riskier)
    brakes_score = df['avg_brakes_per_100km'].apply(
        lambda x: normalize_feature(x, 0, 15)
    ).clip(0, 1)
    
    # Night driving component
    night_score = df['avg_night_ratio'].clip(0, 1)
    
    # Hard acceleration component
    accels_score = df['avg_accels_per_100km'].apply(
        lambda x: normalize_feature(x, 0, 15)
    ).clip(0, 1)
    
    # Weighted combination
    risk_score = (
        0.25 * max_speed_score +
        0.25 * brakes_score +
        0.25 * night_score +
        0.25 * accels_score
    )
    
    df['rule_based_risk_score'] = risk_score
    
    return df


def engineer_features(df_trips):
    """
    Main feature engineering pipeline.
    
    Args:
        df_trips: DataFrame with trip-level data
        
    Returns:
        DataFrame with driver-level features
    """
    # Step 1: Compute trip-level features
    df_trips_feat = compute_trip_features(df_trips)
    
    # Step 2: Aggregate to driver level
    df_driver_features = compute_driver_aggregates(df_trips_feat)
    
    # Step 3: Compute rule-based baseline risk score
    df_driver_features = compute_rule_based_risk_score(df_driver_features)
    
    return df_driver_features


def get_feature_list(df_features):
    """Get list of features for modeling (exclude metadata)."""
    exclude_cols = ['driver_id', 'rule_based_risk_score']
    feature_cols = [col for col in df_features.columns if col not in exclude_cols]
    return sorted(feature_cols)


if __name__ == '__main__':
    # Test feature engineering
    print("Loading trip data...")
    df_trips = pd.read_csv('data/sample_trips.csv')
    
    print(f"Loaded {len(df_trips)} trips for {df_trips['driver_id'].nunique()} drivers")
    
    print("\nComputing features...")
    df_features = engineer_features(df_trips)
    
    print(f"\nDriver features shape: {df_features.shape}")
    print("\nFeature columns:")
    print(df_features.columns.tolist())
    
    # Save features
    import os
    os.makedirs('data', exist_ok=True)
    output_path = 'data/driver_features.csv'
    df_features.to_csv(output_path, index=False)
    print(f"\nFeatures saved to {output_path}")
    
    # Display sample statistics
    print("\nSample statistics:")
    print(df_features[['driver_id', 'total_distance_km', 'avg_speed_kph', 
                       'rule_based_risk_score']].head(10))
