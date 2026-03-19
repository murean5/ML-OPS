"""Observability tests for Prometheus metrics."""

import sys
from pathlib import Path

from prometheus_client import generate_latest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_metrics_endpoint_exposed():
    """The FastAPI app should expose Prometheus metrics."""
    from app.main import app

    client = TestClient(app)
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]
    assert "http_requests_total" in response.text


def test_predict_observes_inference_histogram(tmp_path):
    """Successful predictions should emit custom inference latency metrics."""
    from app.models import LinearModel
    from app.services.model_service import model_service

    X = [[1.0, 2.0], [2.0, 3.0], [3.0, 4.0]]
    y = [5.0, 8.0, 11.0]
    model = LinearModel({"alpha": 1.0})
    model.train(X, y)

    model_id = "test-observability-model"
    model_path = tmp_path / f"{model_id}.pkl"
    model.save(str(model_path))

    model_service.models[model_id] = {
        "model_id": model_id,
        "model_type": "linear",
        "dataset_id": "dataset",
        "hyperparameters": {"alpha": 1.0},
        "created_at": None,
        "status": "trained",
        "model_path": str(model_path),
        "clearml_model_id": None,
        "metrics": None,
    }

    try:
        predictions = model_service.predict(model_id, [[1.5, 2.5]])
        assert len(predictions) == 1

        metrics_text = generate_latest().decode("utf-8")
        assert 'ml_inference_duration_seconds_count{model_type="linear"}' in metrics_text
        assert 'ml_inference_duration_seconds_bucket{le="+Inf",model_type="linear"}' in metrics_text
    finally:
        del model_service.models[model_id]
