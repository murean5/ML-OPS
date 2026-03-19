"""Seed a reusable dataset and model for load testing."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import cast

import httpx


BASE_URL = os.getenv("LOAD_TEST_BASE_URL", "http://localhost:8000")
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SEED_FILE = PROJECT_ROOT / "load_tests" / ".seed.json"
SAMPLE_DATASET = PROJECT_ROOT / "example_data" / "sample_dataset.csv"
MODEL_TYPE = "random_forest"
HYPERPARAMETERS = {"n_estimators": 25, "max_depth": 5, "random_state": 42}
PREDICT_PAYLOAD = {"features": [[11.0, 12.0, 13.0]]}


def get_or_create_dataset(client: httpx.Client) -> str:
    """Return an existing sample dataset id or upload it once."""
    response = client.get("/api/v1/datasets")
    response.raise_for_status()

    for dataset in response.json():
        if dataset.get("file_name") == SAMPLE_DATASET.name:
            return cast(str, dataset["dataset_id"])

    with SAMPLE_DATASET.open("rb") as file:
        upload_response = client.post(
            "/api/v1/datasets/upload",
            files={"file": (SAMPLE_DATASET.name, file, "text/csv")},
            data={"format": "csv"},
        )
    upload_response.raise_for_status()
    return cast(str, upload_response.json()["dataset_id"])


def get_or_create_model(client: httpx.Client, dataset_id: str) -> str:
    """Return a trained model id suitable for predict load testing."""
    response = client.get("/api/v1/models")
    response.raise_for_status()

    for model in response.json():
        if model.get("dataset_id") == dataset_id and model.get("model_type") == MODEL_TYPE:
            return cast(str, model["model_id"])

    train_response = client.post(
        "/api/v1/models/train",
        json={
            "model_type": MODEL_TYPE,
            "dataset_id": dataset_id,
            "hyperparameters": HYPERPARAMETERS,
        },
    )
    train_response.raise_for_status()
    return cast(str, train_response.json()["model_id"])


def main() -> None:
    """Prepare seed metadata for Locust scenarios."""
    with httpx.Client(base_url=BASE_URL, timeout=60.0, trust_env=False) as client:
        dataset_id = get_or_create_dataset(client)
        model_id = get_or_create_model(client, dataset_id)

    payload = {
        "base_url": BASE_URL,
        "dataset_id": dataset_id,
        "model_id": model_id,
        "predict_payload": PREDICT_PAYLOAD,
    }
    SEED_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"Seeded dataset_id={dataset_id}")
    print(f"Seeded model_id={model_id}")
    print(f"Seed file: {SEED_FILE}")


if __name__ == "__main__":
    main()
