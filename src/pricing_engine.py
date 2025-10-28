"""
Pricing engine for telematics-based insurance.
Converts risk scores into premium adjustments.
"""

import numpy as np
import joblib
import json
import pandas as pd


class PricingEngine:
    """Premium calculation engine based on risk scores."""
    
    def __init__(self, model_path='models/model.joblib', metadata_path='models/metadata.json'):
        """Initialize pricing engine with trained model."""
        self.model = joblib.load(model_path)
        
        with open(metadata_path, 'r') as f:
            self.metadata = json.load(f)
        
        self.feature_list = self.metadata['features']
        self.alpha = 0.25  # Risk adjustment factor
        self.min_multiplier = 0.7  # Minimum premium (30% discount)
        self.max_multiplier = 1.25  # Maximum premium (25% surcharge)
    
    def predict_risk_score(self, driver_features):
        """
        Predict risk score for a driver.
        
        Args:
            driver_features: dict with driver features
            
        Returns:
            risk_score: float between 0 and 1
        """
        # Extract features in correct order
        X = np.array([driver_features[f] for f in self.feature_list]).reshape(1, -1)
        
        # Predict probability of high risk
        risk_score = self.model.predict_proba(X)[0, 1]
        
        return risk_score
    
    def calculate_premium(self, base_premium, risk_score):
        """
        Calculate adjusted premium based on risk score.
        
        Formula:
        premium_new = base_premium * (1 + alpha * (risk_score - 0.5) * 2)
        Capped between min_multiplier and max_multiplier
        
        Args:
            base_premium: float, base annual premium
            risk_score: float, risk score between 0 and 1
            
        Returns:
            dict with premium details
        """
        # Calculate adjustment factor
        adjustment_factor = 1 + self.alpha * (risk_score - 0.5) * 2
        
        # Apply multiplier limits
        multiplier = np.clip(adjustment_factor, self.min_multiplier, self.max_multiplier)
        
        # Calculate new premium
        premium_new = base_premium * multiplier
        
        # Calculate changes
        premium_delta = premium_new - base_premium
        premium_delta_pct = (premium_delta / base_premium) * 100
        
        return {
            'base_premium': base_premium,
            'risk_score': risk_score,
            'premium_multiplier': multiplier,
            'premium_new': premium_new,
            'premium_delta': premium_delta,
            'premium_delta_pct': premium_delta_pct
        }


def demo_pricing_engine():
    """Demonstrate premium calculation for example drivers."""
    print("=" * 80)
    print("Telematics Insurance Pricing Engine - Demo")
    print("=" * 80)
    
    # Initialize engine
    print("\nLoading pricing engine...")
    engine = PricingEngine()
    
    # Load driver features
    print("Loading driver features...")
    df_features = pd.read_csv('data/driver_features.csv')
    
    # Select 3 example drivers (low, medium, high risk)
    example_drivers = []
    
    # Low risk driver (bottom 20%)
    low_risk_driver = df_features.nsmallest(1, 'rule_based_risk_score').iloc[0]
    example_drivers.append(('Low Risk Driver', low_risk_driver))
    
    # Medium risk driver (median)
    medium_risk_driver = df_features.iloc[df_features['rule_based_risk_score'].argsort()[len(df_features)//2]]
    example_drivers.append(('Medium Risk Driver', medium_risk_driver))
    
    # High risk driver (top 20%)
    high_risk_driver = df_features.nlargest(1, 'rule_based_risk_score').iloc[0]
    example_drivers.append(('High Risk Driver', high_risk_driver))
    
    # Calculate premiums for each driver
    base_premium = 1000  # $1000 annual premium
    
    print(f"\nBase Annual Premium: ${base_premium:.2f}")
    print("\n" + "=" * 80)
    
    for driver_name, driver in example_drivers:
        print(f"\n{driver_name} (ID: {driver['driver_id']:.0f})")
        print("-" * 80)
        
        # Extract features
        driver_features = driver.to_dict()
        
        # Predict risk score
        risk_score = engine.predict_risk_score(driver_features)
        
        # Calculate premium
        result = engine.calculate_premium(base_premium, risk_score)
        
        # Display results
        print(f"Risk Score:           {risk_score:.4f}")
        print(f"Premium Multiplier:   {result['premium_multiplier']:.2f}x")
        print(f"Adjusted Premium:     ${result['premium_new']:.2f}")
        print(f"Premium Change:       ${result['premium_delta']:.2f} ({result['premium_delta_pct']:+.1f}%)")
    
    print("\n" + "=" * 80)
    print("\nPricing Formula:")
    print(f"  premium_new = base_premium * (1 + {engine.alpha} * (risk_score - 0.5) * 2)")
    print(f"  Capped between {engine.min_multiplier}x and {engine.max_multiplier}x")
    print("=" * 80)


if __name__ == '__main__':
    demo_pricing_engine()
