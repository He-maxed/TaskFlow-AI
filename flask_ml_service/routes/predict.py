"""REST API routes for TaskFlow AI Flask ML microservice."""

import logging

from flask import Blueprint, current_app, jsonify, request

logger = logging.getLogger(__name__)

ml_bp = Blueprint("ml", __name__)


@ml_bp.get("/health")
def health():
    """Return service health and model readiness."""
    classifier = current_app.extensions["classifier"]
    loaded = classifier.is_loaded
    status_code = 200 if loaded else 503
    return (
        jsonify(
            {
                "status": "healthy" if loaded else "degraded",
                "model_loaded": loaded,
                "service": "taskflow-ml-service",
            }
        ),
        status_code,
    )


@ml_bp.get("/model-info")
def model_info():
    """Return model metadata and supported priority classes."""
    classifier = current_app.extensions["classifier"]
    return jsonify(classifier.info()), 200


@ml_bp.post("/predict-priority")
def predict_priority():
    """Validate task description and return predicted priority with confidence."""
    classifier = current_app.extensions["classifier"]
    if not classifier.is_loaded:
        return jsonify({"error": "ML model is not loaded"}), 503

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be valid JSON."}), 400

    description = payload.get("description")
    if not isinstance(description, str) or not description.strip():
        return jsonify({"error": "Field 'description' must be a non-empty string."}), 400

    if len(description) > 5000:
        return jsonify({"error": "Field 'description' exceeds 5000 character limit."}), 400

    try:
        prediction = classifier.predict(description)
        logger.info(
            "Predicted priority=%s confidence=%.4f",
            prediction["predicted_priority"],
            prediction["confidence"],
        )
        return jsonify(prediction), 200
    except Exception as exc:
        logger.exception("Prediction inference failed: %s", exc)
        return jsonify({"error": "Inference failed"}), 500
