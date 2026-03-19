"""Prometheus metrics helpers."""

from __future__ import annotations

from fastapi import FastAPI
from prometheus_client import Histogram
from prometheus_fastapi_instrumentator import Instrumentator


INFERENCE_DURATION_SECONDS = Histogram(
    "ml_inference_duration_seconds",
    "Application-level inference duration in seconds",
    labelnames=("model_type",),
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)


def instrument_fastapi(app: FastAPI) -> None:
    """Attach Prometheus-compatible instrumentation to the FastAPI app."""
    Instrumentator().instrument(app).expose(
        app,
        endpoint="/metrics",
        include_in_schema=False,
        should_gzip=True,
    )
