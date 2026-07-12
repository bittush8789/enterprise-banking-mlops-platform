import pytest
from fastapi.testclient import TestClient
import numpy as np
import pandas as pd
import joblib
import os
from inference.predict import app, load_model
from training.train import generate_mock_data, train_model, preprocess_data

client = TestClient(app)

@pytest.fixture(scope="module")
def setup_dummy_model():
    """
    Creates a dummy model, saves it to models/model.joblib for integration testing.
    """
    os.makedirs('models', exist_ok=True)
    df = generate_mock_data(n_samples=200)
    X_train, _, y_train, _ = preprocess_data(df)
    clf = train_model(X_train, y_train, n_estimators=10, max_depth=3)
    
    model_path = 'models/model.joblib'
    joblib.dump(clf, model_path)
    
    # Reload model inside fastapi state
    load_model()
    yield model_path
    
    # Clean up after tests run
    if os.path.exists(model_path):
        os.remove(model_path)

def test_mock_data_generation():
    df = generate_mock_data(n_samples=100)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 100
    assert 'is_fraud' in df.columns

def test_health_endpoint(setup_dummy_model):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_predict_success(setup_dummy_model):
    payload = {
        "transaction_amount": 150.50,
        "hour_of_day": 14,
        "user_age": 35,
        "transaction_velocity": 1.2
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "fraud_probability" in data
    assert "is_fraud" in data
    assert data["is_fraud"] in [0, 1]

def test_predict_invalid_data(setup_dummy_model):
    # Invalid hour of day (25) and invalid negative transaction amount
    payload = {
        "transaction_amount": -10.0,
        "hour_of_day": 25,
        "user_age": 12, # Invalid age (under 18)
        "transaction_velocity": 0.0
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422 # Unprocessable Entity
