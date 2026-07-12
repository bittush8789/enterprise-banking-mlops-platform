import os
import sys
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

def load_validation_data():
    """
    Loads validation data. Generates a fresh evaluation split if file is missing.
    """
    if os.path.exists('data/transactions.csv'):
        df = pd.read_csv('data/transactions.csv')
    else:
        # Fallback dataset creation
        import numpy as np
        np.random.seed(99)
        df = pd.DataFrame({
            'transaction_amount': np.random.exponential(scale=50, size=1000),
            'hour_of_day': np.random.randint(0, 24, size=1000),
            'user_age': np.random.randint(18, 85, size=1000),
            'transaction_velocity': np.random.normal(loc=2, scale=1.5, size=1000),
            'is_fraud': np.random.binomial(1, p=0.05, size=1000)
        })
    
    X = df.drop(columns=['is_fraud'])
    y = df['is_fraud']
    return X, y

def main():
    model_path = 'models/model.joblib'
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        sys.exit(1)

    print("Loading model and validation data...")
    clf = joblib.load(model_path)
    X, y = load_validation_data()

    print("Running evaluation tests...")
    preds = clf.predict(X)
    probs = clf.predict_proba(X)[:, 1]

    accuracy = accuracy_score(y, preds)
    f1 = f1_score(y, preds, zero_division=0)
    auc_roc = roc_auc_score(y, probs)

    print(f"Accuracy:  {accuracy:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print(f"AUC-ROC:   {auc_roc:.4f}")

    # Set quality gate parameters
    min_f1_threshold = 0.50 # Low for mock simulation data, adjustable for actual systems
    min_auc_roc_threshold = 0.60

    if f1 < min_f1_threshold or auc_roc < min_auc_roc_threshold:
        print("FAIL: Model performance fell below enterprise acceptance thresholds.")
        sys.exit(1)
    
    print("SUCCESS: Model passed quality checks.")
    sys.exit(0)

if __name__ == '__main__':
    main()
