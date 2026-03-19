"""Tests for Pydantic schemas."""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.schemas.models import (
    TrainRequest,
    PredictRequest,
    PredictResponse,
    ModelInfo,
    FeatureImportanceResponse,
    HealthResponse,
)


def test_train_request():
    """TrainRequest validates."""
    r = TrainRequest(model_type="linear", dataset_id="abc", hyperparameters={"alpha": 1.0})
    assert r.model_type == "linear"
    assert r.dataset_id == "abc"
    assert r.hyperparameters["alpha"] == 1.0


def test_predict_request_list():
    """PredictRequest accepts list of lists."""
    r = PredictRequest(features=[[1.0, 2.0], [3.0, 4.0]])
    assert len(r.features) == 2


def test_predict_request_dict():
    """PredictRequest accepts list of dicts."""
    r = PredictRequest(features=[{"a": 1.0, "b": 2.0}])
    assert len(r.features) == 1


def test_predict_response():
    """PredictResponse validates."""
    r = PredictResponse(predictions=[1.5, 2.5], model_id="xyz")
    assert r.predictions == [1.5, 2.5]
    assert r.model_id == "xyz"


def test_model_info():
    """ModelInfo validates."""
    m = ModelInfo(
        model_id="id",
        model_type="linear",
        dataset_id="ds",
        hyperparameters={},
        created_at=datetime.now(),
        status="trained",
    )
    assert m.model_id == "id"
    assert m.status == "trained"


def test_feature_importance_response():
    """FeatureImportanceResponse validates."""
    f = FeatureImportanceResponse(feature_names=["f0", "f1"], importance=[0.6, 0.4])
    assert f.feature_names == ["f0", "f1"]
    assert sum(f.importance) == 1.0


def test_health_response():
    """HealthResponse has defaults."""
    h = HealthResponse()
    assert h.status == "healthy"
    assert "0.1" in h.version
