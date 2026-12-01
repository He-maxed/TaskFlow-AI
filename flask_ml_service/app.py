"""Flask ML microservice application factory."""

import logging
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from flask import Flask, jsonify

from flask_ml_service.routes.predict import ml_bp
from flask_ml_service.services.classifier import PriorityClassifierService

load_dotenv()

logging.basicConfig(
    level=os.getenv("FLASK_LOG_LEVEL", "INFO"),
    format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
)


def create_app(
    model_path: Optional[Path] = None,
    classifier_override: Optional[PriorityClassifierService] = None,
    load_on_start: bool = True,
) -> Flask:
    """Create and configure the Flask ML application."""
    app = Flask(__name__)

    resolved_path = model_path or Path(os.getenv("ML_MODEL_PATH", "ml/models/priority_model.pkl"))
    classifier = classifier_override or PriorityClassifierService(model_path=resolved_path)
    if load_on_start and classifier_override is None:
        classifier.load()

    app.extensions["classifier"] = classifier
    app.register_blueprint(ml_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({"error": "Method not allowed"}), 405

    return app


app = create_app(load_on_start=os.getenv("FLASK_SKIP_MODEL_LOAD", "0") != "1")

if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", "5001"))
    debug = os.getenv("FLASK_DEBUG", "False").lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=port, debug=debug)
