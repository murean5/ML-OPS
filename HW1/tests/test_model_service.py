"""Model service unit tests."""

import os
import pytest
from pathlib import Path

# Add project root
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

# Env before imports
os.environ.setdefault("MODELS_DIR", "models")
os.environ.setdefault("DATASETS_DIR", "data")


def test_get_feature_importance(tmp_path):
    """Feature importance returns valid structure for random_forest."""
    from app.services.model_service import model_service
    from app.models import RandomForestModel

    # Train minimal RF and save
    X = [[1.0, 2.0, 3.0], [2.0, 3.0, 4.0], [3.0, 4.0, 5.0]]
    y = [6.0, 9.0, 12.0]
    model = RandomForestModel({"n_estimators": 3, "random_state": 42})
    model.train(X, y)

    model_id = "test-fi-model"
    pkl_path = tmp_path / f"{model_id}.pkl"
    model.save(str(pkl_path))

    # Register in model_service
    model_service.models[model_id] = {
        "model_id": model_id,
        "model_type": "random_forest",
        "dataset_id": "x",
        "hyperparameters": {},
        "model_path": str(pkl_path),
        "clearml_model_id": None,
    }

    try:
        result = model_service.get_feature_importance(model_id)
        assert "feature_names" in result
        assert "importance" in result
        assert len(result["feature_names"]) == 3
        assert len(result["importance"]) == 3
        assert abs(sum(result["importance"]) - 1.0) < 0.001
    finally:
        del model_service.models[model_id]


def test_get_feature_importance_not_found():
    """Feature importance for unknown model raises."""
    from app.services.model_service import model_service

    with pytest.raises(ValueError, match="не найдена"):
        model_service.get_feature_importance("nonexistent-model-id-xyz")


def test_get_feature_importance_linear(tmp_path):
    """Feature importance for linear model."""
    from app.services.model_service import model_service
    from app.models import LinearModel

    X = [[1.0, 2.0, 3.0], [2.0, 3.0, 4.0], [3.0, 4.0, 5.0]]
    y = [6.0, 9.0, 12.0]
    model = LinearModel({"alpha": 1.0})
    model.train(X, y)
    model_id = "test-linear-fi"
    pkl_path = tmp_path / f"{model_id}.pkl"
    model.save(str(pkl_path))
    model_service.models[model_id] = {
        "model_id": model_id,
        "model_type": "linear",
        "dataset_id": "x",
        "hyperparameters": {},
        "model_path": str(pkl_path),
        "clearml_model_id": None,
    }
    try:
        result = model_service.get_feature_importance(model_id)
        assert len(result["feature_names"]) == 3
        assert len(result["importance"]) == 3
        assert abs(sum(result["importance"]) - 1.0) < 0.001
    finally:
        del model_service.models[model_id]


def test_get_available_model_types():
    """get_available_model_types returns list."""
    from app.services.model_service import model_service

    types = model_service.get_available_model_types()
    assert "linear" in types
    assert "random_forest" in types


def test_create_model_linear():
    """create_model returns LinearModel for linear."""
    from app.services.model_service import model_service

    m = model_service.create_model("linear", {"alpha": 1.0})
    assert m is not None
    assert hasattr(m, "predict")


def test_create_model_random_forest():
    """create_model returns RandomForestModel."""
    from app.services.model_service import model_service

    m = model_service.create_model("random_forest", {"n_estimators": 5})
    assert m is not None
