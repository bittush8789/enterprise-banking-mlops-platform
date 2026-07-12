import os
import argparse
import pandas as pd
import numpy as np
import mlflow
import mlflow.sklearn
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import joblib

def generate_mock_data(n_samples=5000):
    """
    Generates a mock credit card transaction dataset.
    Features: transaction_amount, hour_of_day, user_age, transaction_velocity, is_fraud.
    """
    np.random.seed(42)
    amount = np.random.exponential(scale=50, size=n_samples)
    hour = np.random.randint(0, 24, size=n_samples)
    age = np.random.randint(18, 85, size=n_samples)
    velocity = np.random.normal(loc=2, scale=1.5, size=n_samples)
    
    # Simple rule-based fraud simulation to introduce learning patterns
    fraud_prob = 0.01 * (amount / 10) + 0.02 * (velocity ** 2) - 0.005 * hour
    fraud_prob = 1 / (1 + np.exp(-fraud_prob)) # Sigmoid transformation
    is_fraud = np.random.binomial(1, p=np.clip(fraud_prob, 0, 1))

    df = pd.DataFrame({
        'transaction_amount': amount,
        'hour_of_day': hour,
        'user_age': age,
        'transaction_velocity': velocity,
        'is_fraud': is_fraud
    })
    return df

def preprocess_data(df):
    """
    Splits targets and features.
    """
    X = df.drop(columns=['is_fraud'])
    y = df['is_fraud']
    return train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

def train_model(X_train, y_train, n_estimators, max_depth):
    """
    Trains a RandomForest model.
    """
    clf = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=42)
    clf.fit(X_train, y_train)
    return clf

def evaluate_model(clf, X_test, y_test):
    """
    Computes performance metrics.
    """
    predictions = clf.predict(X_test)
    probs = clf.predict_proba(X_test)[:, 1]
    
    metrics = {
        'accuracy': accuracy_score(y_test, predictions),
        'precision': precision_score(y_test, predictions, zero_division=0),
        'recall': recall_score(y_test, predictions, zero_division=0),
        'f1': f1_score(y_test, predictions, zero_division=0),
        'roc_auc': roc_auc_score(y_test, probs)
    }
    return metrics

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n-estimators', type=int, default=100)
    parser.add_argument('--max-depth', type=int, default=10)
    parser.add_argument('--tracking-uri', type=str, default="http://mlflow-service:5000")
    args = parser.parse_args()

    # Set MLflow environment
    os.environ["MLFLOW_TRACKING_URI"] = args.tracking_uri
    mlflow.set_tracking_uri(args.tracking_uri)
    mlflow.set_experiment("Fraud_Detection_System")

    # Load and process data
    print("Generating training dataset...")
    df = generate_mock_data()
    X_train, X_test, y_train, y_test = preprocess_data(df)

    # Save datasets locally for DVC tracking
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/transactions.csv', index=False)
    print("Dataset saved to data/transactions.csv")

    with mlflow.start_run():
        # Log hyperparameters
        mlflow.log_param("n_estimators", args.n_estimators)
        mlflow.log_param("max_depth", args.max_depth)

        # Train
        print(f"Training RandomForest with estimators={args.n_estimators}, depth={args.max_depth}...")
        clf = train_model(X_train, y_train, args.n_estimators, args.max_depth)

        # Evaluate
        metrics = evaluate_model(clf, X_test, y_test)
        print("Model Performance:")
        for metric_name, val in metrics.items():
            print(f" - {metric_name}: {val:.4f}")
            mlflow.log_metric(metric_name, val)

        # Log Model
        mlflow.sklearn.log_model(clf, "model", registered_model_name="FraudDetectionRF")
        
        # Save model locally for artifact deployment
        os.makedirs('models', exist_ok=True)
        joblib.dump(clf, 'models/model.joblib')
        print("Model serialized to models/model.joblib")

if __name__ == '__main__':
    # Using python string parsing tricks for arguments parsing
    main()
