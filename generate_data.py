"""
Generate synthetic insurance claims data for training
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_claims_data(n_samples=1000):
    """Generate synthetic insurance claims dataset"""
    
    np.random.seed(42)
    
    # Policy types
    policy_types = ['Auto', 'Health', 'Home', 'Dental', 'Travel']
    claim_reasons = ['accident', 'medical_expense', 'property_damage', 'theft', 'illness']
    
    # Generate data
    data = {
        'claim_id': np.arange(1, n_samples + 1),
        'claim_amount': np.random.lognormal(mean=7, sigma=1.5, size=n_samples),  # Right-skewed
        'claim_frequency': np.random.poisson(lam=1, size=n_samples),
        'years_as_customer': np.random.exponential(scale=5, size=n_samples) + 1,
        'policyholder_age': np.random.normal(loc=45, scale=15, size=n_samples),
        'policy_type': np.random.choice(policy_types, size=n_samples),
        'claim_reason': np.random.choice(claim_reasons, size=n_samples),
    }
    
    # Clip values to reasonable ranges
    data['claim_amount'] = np.clip(data['claim_amount'], 100, 100000)
    data['claim_frequency'] = np.clip(data['claim_frequency'], 0, 10)
    data['years_as_customer'] = np.clip(data['years_as_customer'], 1, 50)
    data['policyholder_age'] = np.clip(data['policyholder_age'], 18, 90)
    
    # Encode policy type
    policy_map = {'Auto': 1, 'Health': 2, 'Home': 3, 'Dental': 4, 'Travel': 5}
    data['policy_type_encoded'] = [policy_map[pt] for pt in data['policy_type']]
    
    # Generate labels based on features with some logic
    approval_labels = []
    for i in range(n_samples):
        # High claim frequency or very high claim amount = likely rejected
        if data['claim_frequency'][i] > 3 or data['claim_amount'][i] > 50000:
            approval = np.random.choice([0, 1], p=[0.7, 0.3])  # 70% reject
        # Long tenure and reasonable amount = likely approved
        elif data['years_as_customer'][i] > 5 and data['claim_amount'][i] < 10000:
            approval = np.random.choice([0, 1], p=[0.2, 0.8])  # 80% approve
        # Medium cases - 60% approve
        else:
            approval = np.random.choice([0, 1], p=[0.4, 0.6])  # 60% approve
        
        approval_labels.append(approval)
    
    data['approval_label'] = approval_labels
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    return df

def generate_csv(output_path='ml_training/data/sample_claims.csv'):
    """Generate and save sample claims data"""
    
    print("Generating synthetic claims data...")
    df = generate_claims_data(n_samples=1000)
    
    # Create directory if not exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    print(f"Data saved to {output_path}")
    
    # Print summary
    print(f"\nDataset Summary:")
    print(f"Total samples: {len(df)}")
    print(f"Approval rate: {df['approval_label'].mean():.2%}")
    print(f"\nData head:\n{df.head()}")
    print(f"\nData statistics:\n{df.describe()}")
    
    return df

if __name__ == '__main__':
    generate_csv()
