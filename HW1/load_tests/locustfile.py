"""Locust scenarios for HW3 load testing."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from locust import HttpUser, between, task


SEED_FILE = Path(__file__).resolve().parent / ".seed.json"
FALLBACK_PREDICT_PAYLOAD = {"features": [[11.0, 12.0, 13.0]]}


def load_seed() -> dict[str, Any]:
    """Load seed metadata produced by seed_data.py."""
    if not SEED_FILE.exists():
        return {}
    seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    return cast(dict[str, Any], seed)


class MLServiceUser(HttpUser):
    """REST-only load profile for the ML service."""

    wait_time = between(1, 3)

    def on_start(self) -> None:
        seed = load_seed()
        self.model_id = seed.get("model_id", "")
        self.predict_payload = seed.get("predict_payload", FALLBACK_PREDICT_PAYLOAD)

    @task(3)
    def health(self) -> None:
        self.client.get("/api/v1/health", name="GET /api/v1/health")

    @task(2)
    def list_models(self) -> None:
        self.client.get("/api/v1/models", name="GET /api/v1/models")

    @task(2)
    def list_datasets(self) -> None:
        self.client.get("/api/v1/datasets", name="GET /api/v1/datasets")

    @task(5)
    def predict(self) -> None:
        if not self.model_id:
            self.client.get("/api/v1/models", name="GET /api/v1/models (seed lookup)")
            return

        self.client.post(
            f"/api/v1/models/{self.model_id}/predict",
            json=self.predict_payload,
            name="POST /api/v1/models/{id}/predict",
        )

    @task(1)
    def controlled_404(self) -> None:
        with self.client.post(
            "/api/v1/models/nonexistent-load-test-model/predict",
            json=self.predict_payload,
            name=("POST /api/v1/models/{id}/predict " "(404)"),
            catch_response=True,
        ) as response:
            if response.status_code == 404:
                response.success()
            else:
                response.failure(f"Expected 404, got {response.status_code}")
