import os
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, make_asgi_app
import uvicorn

app = FastAPI(
    title="Enterprise Fraud Detection Service",
    description="Real-time transaction classification API using Random Forest classifier",
    version="1.0.0"
)

# Prometheus metrics setup
PREDICTIONS_COUNTER = Counter(
    "predictions_total", 
    "Total number of transaction fraud predictions run", 
    ["status"]
)
LATENCY_HISTOGRAM = Histogram(
    "request_latency_seconds", 
    "Latency of transaction verification requests in seconds"
)

# Pydantic schema for validation
class TransactionRequest(BaseModel):
    transaction_amount: float = Field(..., gt=0, description="Amount of currency processed")
    hour_of_day: int = Field(..., ge=0, le=23, description="Hour the transaction occurs (0-23)")
    user_age: int = Field(..., ge=18, le=120, description="Age of the transacting client")
    transaction_velocity: float = Field(..., description="Number of transactions in last 10 minutes")

class PredictionResponse(BaseModel):
    fraud_probability: float
    is_fraud: int

# Global model variable
model = None

@app.on_event("startup")
def load_model():
    global model
    model_path = os.getenv("MODEL_PATH", "models/model.joblib")
    if os.path.exists(model_path):
        print(f"Loading serialized model from {model_path}...")
        model = joblib.load(model_path)
    else:
        print(f"Warning: Model not found at {model_path}. Predict requests will fail.")

# Add Prometheus metrics exposition endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.post("/predict", response_model=PredictionResponse)
def predict(request: TransactionRequest):
    global model
    if model is None:
        PREDICTIONS_COUNTER.labels(status="error_no_model").inc()
        raise HTTPException(status_code=503, detail="Prediction model is currently unavailable")

    try:
        # Convert request to pandas DataFrame
        input_data = pd.DataFrame([{
            'transaction_amount': request.transaction_amount,
            'hour_of_day': request.hour_of_day,
            'user_age': request.user_age,
            'transaction_velocity': request.transaction_velocity
        }])

        with LATENCY_HISTOGRAM.time():
            # Get prediction probabilities
            prob = model.predict_proba(input_data)[0][1]
            pred = int(model.predict(input_data)[0])

        PREDICTIONS_COUNTER.labels(status="success").inc()
        return PredictionResponse(fraud_probability=float(prob), is_fraud=pred)

    except Exception as e:
        PREDICTIONS_COUNTER.labels(status="exception").inc()
        raise HTTPException(status_code=500, detail=f"Inference pipeline execution error: {str(e)}")

@app.get("/health")
def health_check():
    if model is None:
        return {"status": "unhealthy", "model_loaded": False}
    return {"status": "healthy", "model_loaded": True}

if __name__ == "__main__":
    uvicorn.run("predict:app", host="0.0.0.0", port=8000, reload=True)
