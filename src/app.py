from __future__ import annotations

from flask import Flask, jsonify, request

from src.api_schema import validate_request
from src.inference import InferencePipeline

app = Flask(__name__)

pipeline = InferencePipeline()


@app.route("/predict", methods=["POST"])
def predict() -> tuple:
    try:
        payload = request.get_json(force=True)
        validate_request(payload)
        prediction = pipeline.predictAPI(payload)
        return jsonify({"prediction": float(prediction)}), 200
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
