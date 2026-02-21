"""Tests for ML models (LinearModel, RandomForestModel)."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ.setdefault("MODELS_DIR", "models")
os.environ.setdefault("DATASETS_DIR", "data")

from app.models import LinearModel, RandomForestModel


def test_linear_model_train_predict():
    """Linear model trains and predicts."""
    X = [[1.0, 2.0], [2.0, 3.0], [3.0, 4.0]]
    y = [5.0, 8.0, 11.0]
    model = LinearModel({"alpha": 1.0, "random_state": 42})
    metrics = model.train(X, y)
    assert "r2_score" in metrics
    assert "mae" in metrics
    assert metrics["r2_score"] > 0.9
    pred = model.predict([[1.5, 2.5]])
    assert len(pred) == 1
    assert 6 < pred[0] < 9


def test_random_forest_model_train_predict():
    """RandomForest model trains and predicts."""
    X = [[1.0, 2.0, 3.0], [2.0, 3.0, 4.0], [3.0, 4.0, 5.0]]
    y = [6.0, 9.0, 12.0]
    model = RandomForestModel({"n_estimators": 5, "random_state": 42})
    metrics = model.train(X, y)
    assert "r2_score" in metrics
    pred = model.predict([[2.0, 3.0, 4.0]])
    assert len(pred) == 1
    assert 8 < pred[0] < 10


def test_linear_model_save_load(tmp_path):
    """Linear model save/load roundtrip."""
    X = [[1.0, 2.0], [2.0, 3.0]]
    y = [5.0, 8.0]
    m1 = LinearModel({"alpha": 1.0})
    m1.train(X, y)
    path = tmp_path / "model.pkl"
    m1.save(str(path))
    m2 = LinearModel({})
    m2.load(str(path))
    assert m2.predict([[1.0, 2.0]])[0] == m1.predict([[1.0, 2.0]])[0]


def test_create_model_unknown_type():
    """create_model raises for unknown type."""
    import pytest
    from app.services.model_service import model_service

    with pytest.raises(ValueError, match="Неизвестный тип"):
        model_service.create_model("unknown_type", {})
