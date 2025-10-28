"""
Model training for telematics-based insurance risk scoring.
Uses RandomForest classifier to predict driver risk level.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
import joblib
import json
from feature_engineer import get_feature_list


def create_target_labels(df_features):
    """Create binary target labels based on rule-based risk score."""
    # Use rule-based risk score as proxy for actual claims
    # High risk score = higher probability of claims
    median_risk = df_features['rule_based_risk_score'].median()
    df_features['is_high_risk'] = (df_features['rule_based_risk_score'] > median_risk).astype(int)
    
    return df_features


def train_random_forest(df_features, feature_cols, n_estimators=100, random_state=42):
    """Train RandomForest classifier."""
    X = df_features[feature_cols].values
    y = df_features['is_high_risk'].values
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=random_state, stratify=y
    )
    
    # Train model
    print("Training RandomForest classifier...")
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=random_state,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    accuracy = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_proba)
    
    print(f"\nModel Performance:")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"AUC: {auc:.4f}")
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Low Risk', 'High Risk']))
    
    # Feature importances
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\nTop 10 Features by Importance:")
    print(feature_importance.head(10).to_string(index=False))
    
    return model, accuracy, auc, feature_importance


def save_model_and_metadata(model, feature_cols, metrics, output_dir='models'):
    """Save model and metadata."""
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    # Save model
    model_path = f'{output_dir}/model.joblib'
    joblib.dump(model, model_path)
    print(f"\nModel saved to {model_path}")
    
    # Save feature list and metadata
    metadata = {
        'features': feature_cols,
        'metrics': metrics,
        'model_type': 'RandomForestClassifier',
        'n_features': len(feature_cols),
        'n_estimators': model.n_estimators
    }
    
    metadata_path = f'{output_dir}/metadata.json'
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"Metadata saved to {metadata_path}")


if __name__ == '__main__':
    # Load features
    print("Loading driver features...")
    df_features = pd.read_csv('data/driver_features.csv')
    print(f"Loaded features for {len(df_features)} drivers")
    
    # Create target labels
    df_features = create_target_labels(df_features)
    
    # Get feature columns (exclude is_high_risk since it's the target)
    feature_cols = [col for col in get_feature_list(df_features) if col != 'is_high_risk']
    print(f"\nUsing {len(feature_cols)} features")
    
    # Train model
    model, accuracy, auc, feature_importance = train_random_forest(
        df_features, 
        feature_cols,
        n_estimators=100,
        random_state=42
    )
    
    # Save model
    metrics = {
        'accuracy': float(accuracy),
        'auc': float(auc)
    }
    save_model_and_metadata(model, feature_cols, metrics)
    
    # Save feature importance
    importance_path = 'models/feature_importance.csv'
    feature_importance.to_csv(importance_path, index=False)
    print(f"Feature importance saved to {importance_path}")
