"""Flask backend for Local CPU OCR to Braille Reader Simulation."""

import io
import os
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from PIL import Image

from braille import word_to_braille
from create_sample_image import generate_sample_document
from ocr_engine import get_ocr_engine, process_image_ocr

app = Flask(__name__)
CORS(app)

SAMPLE_IMAGE_PATH = os.path.join(os.path.dirname(__file__), "sample_document.png")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff"}


def _ensure_sample_image() -> str:
    if not os.path.exists(SAMPLE_IMAGE_PATH):
        generate_sample_document(SAMPLE_IMAGE_PATH)
    return SAMPLE_IMAGE_PATH


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "ok",
            "engine": "RapidOCR ONNXRuntime (CPU)",
            "device": "CPU",
        }
    )


@app.route("/api/sample-image", methods=["GET"])
def sample_image():
    path = _ensure_sample_image()
    return send_file(path, mimetype="image/png")


@app.route("/api/ocr", methods=["POST"])
def ocr_endpoint():
    if "file" not in request.files:
        return jsonify({"error": "No image file provided under form field 'file'."}), 400

    uploaded = request.files["file"]
    if not uploaded or not uploaded.filename:
        return jsonify({"error": "Empty filename."}), 400

    ext = uploaded.filename.rsplit(".", 1)[-1].lower() if "." in uploaded.filename else ""
    if ext and ext not in ALLOWED_EXTENSIONS:
        return (
            jsonify(
                {
                    "error": f"Unsupported file type '.{ext}'. Upload PNG, JPG, WEBP, BMP, or TIFF."
                }
            ),
            400,
        )

    try:
        raw_bytes = uploaded.read()
        image = Image.open(io.BytesIO(raw_bytes))
        result = process_image_ocr(image)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": f"Failed to process image: {str(exc)}"}), 500


@app.route("/api/braille", methods=["POST"])
def braille_text_endpoint():
    """Convert raw text to Braille words directly (useful for testing or manual input)."""
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    if not text:
        return jsonify({"error": "No text provided."}), 400

    tokens = text.split()
    words = []
    for idx, token in enumerate(tokens):
        b = word_to_braille(token)
        if b["cells"]:
            words.append(
                {
                    "index": idx,
                    "word": token,
                    "unicode": b["unicode"],
                    "cells": b["cells"],
                    "confidence": 1.0,
                    "bbox": None,
                }
            )
    return jsonify({"fullText": text, "wordCount": len(words), "words": words})


if __name__ == "__main__":
    _ensure_sample_image()
    # Warm up local CPU OCR model on startup so first request is instant
    print("Initializing local CPU OCR model (RapidOCR ONNXRuntime)...")
    get_ocr_engine()
    print("OCR model ready on CPU. Starting Flask server on http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
