"""ML model abstractions used by the service layer."""

from __future__ import annotations

import pickle
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, cast

import numpy as np
from sklearn.ensemble import (  # type: ignore[import-untyped]
    RandomForestRegressor,
)
from sklearn.linear_model import Ridge  # type: ignore[import-untyped]
from sklearn.metrics import (  # type: ignore[import-untyped]
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)


class BaseMLModel(ABC):
    """Base abstraction for trainable regression models."""

    def __init__(self, hyperparameters: Dict[str, Any]):
        self.hyperparameters = hyperparameters or {}
        self.estimator: Any = None

    @abstractmethod
    def _build_estimator(self) -> Any:
        """Create the underlying sklearn estimator."""

    def train(self, X: List[List[float]], y: List[float]) -> Dict[str, float]:
        """Train the estimator and return basic regression metrics."""
        if not X or not y:
            raise ValueError("Для обучения модели нужны признаки и целевая переменная")

        self.estimator = self._build_estimator()
        x_array = np.asarray(X, dtype=float)
        y_array = np.asarray(y, dtype=float)
        self.estimator.fit(x_array, y_array)
        predictions = self.estimator.predict(x_array)

        mse = mean_squared_error(y_array, predictions)
        return {
            "r2_score": float(r2_score(y_array, predictions)),
            "mae": float(mean_absolute_error(y_array, predictions)),
            "mse": float(mse),
            "rmse": float(np.sqrt(mse)),
        }

    def predict(self, X: List[List[float]]) -> List[float]:
        """Generate predictions for input samples."""
        if self.estimator is None:
            raise ValueError("Модель не загружена и не обучена")

        x_array = np.asarray(X, dtype=float)
        predictions = self.estimator.predict(x_array)
        return cast(List[float], np.asarray(predictions, dtype=float).tolist())

    def save(self, path: str) -> None:
        """Persist the estimator and hyperparameters to disk."""
        if self.estimator is None:
            raise ValueError("Нельзя сохранить необученную модель")

        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as file:
            pickle.dump(
                {
                    "hyperparameters": self.hyperparameters,
                    "estimator": self.estimator,
                },
                file,
            )

    def load(self, path: str) -> None:
        """Load the estimator and hyperparameters from disk."""
        with open(path, "rb") as file:
            payload = pickle.load(file)

        if isinstance(payload, dict) and "estimator" in payload:
            self.hyperparameters = payload.get("hyperparameters", {})
            self.estimator = payload["estimator"]
            return

        self.estimator = payload


class LinearModel(BaseMLModel):
    """Ridge regression wrapper."""

    def _build_estimator(self) -> Ridge:
        return Ridge(**self.hyperparameters)


class RandomForestModel(BaseMLModel):
    """Random forest regressor wrapper."""

    def _build_estimator(self) -> RandomForestRegressor:
        return RandomForestRegressor(**self.hyperparameters)
