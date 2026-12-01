"""HTTP client for integrating Django with the Flask ML priority service."""

import logging
from dataclasses import dataclass
from typing import Optional

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

VALID_PRIORITIES = {"LOW", "MEDIUM", "HIGH"}


@dataclass
class PredictionResult:
    """Structured result returned by the ML client."""

    available: bool
    predicted_priority: Optional[str] = None
    confidence: Optional[float] = None
    probabilities: Optional[dict[str, float]] = None
    model_version: str = "1.0.0"
    error_message: Optional[str] = None


def predict_task_priority(description: str) -> PredictionResult:
    """Call Flask ML microservice /predict-priority with timeout and safe fallback."""
    cleaned = (description or "").strip()
    if not cleaned:
        return PredictionResult(
            available=False,
            error_message="Task description is required for AI priority prediction.",
        )

    url = f"{settings.ML_SERVICE_URL}/predict-priority"
    timeout = settings.ML_SERVICE_TIMEOUT

    try:
        response = requests.post(
            url,
            json={"description": cleaned},
            timeout=timeout,
        )
    except requests.Timeout:
        logger.warning("ML service timed out after %ss calling %s", timeout, url)
        return PredictionResult(
            available=False,
            error_message="AI priority service timed out. Please select a priority manually.",
        )
    except requests.RequestException as exc:
        logger.warning("ML service unreachable at %s: %s", url, exc)
        return PredictionResult(
            available=False,
            error_message=(
                "AI priority service is currently unavailable. "
                "Please select a priority manually."
            ),
        )

    if response.status_code != 200:
        logger.warning("ML service returned HTTP %s: %s", response.status_code, response.text[:200])
        return PredictionResult(
            available=False,
            error_message=(
                "AI priority service could not process this request. "
                "Please select manually."
            ),
        )

    try:
        payload = response.json()
    except ValueError:
        logger.warning("ML service returned invalid JSON payload")
        return PredictionResult(
            available=False,
            error_message="Received an invalid response from AI service. Please select manually.",
        )

    priority = str(payload.get("predicted_priority", "")).upper()
    confidence = payload.get("confidence")
    if priority not in VALID_PRIORITIES or not isinstance(confidence, (int, float)):
        logger.warning("ML service payload validation failed: %s", payload)
        return PredictionResult(
            available=False,
            error_message="AI service returned incomplete prediction data. Please select manually.",
        )

    return PredictionResult(
        available=True,
        predicted_priority=priority,
        confidence=float(confidence),
        probabilities=payload.get("probabilities"),
        model_version=str(payload.get("model_version", "1.0.0")),
    )
