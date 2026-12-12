"""Flask application for the Cipher Building learning app."""

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

import bazeries_cipher
import fractionated_cipher
import homophonic_substitution_cipher
import nihilist_cipher
import running_key_cipher

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024

MAX_TEXT_LENGTH = 10_000
MAX_KEY_LENGTH = 50_000

CIPHERS = {
    "fractionated": fractionated_cipher,
    "running-key": running_key_cipher,
    "nihilist": nihilist_cipher,
    "bazeries": bazeries_cipher,
    "homophonic": homophonic_substitution_cipher,
}


@app.after_request
def add_security_headers(response):
    """Set browser protections and prevent API results from being cached."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self'; "
        "connect-src 'self'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    if request.path == "/api/cipher":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(RequestEntityTooLarge)
def handle_large_request(_error):
    """Return a clear JSON response when a request exceeds the body limit."""
    return jsonify({"error": "Request is too large. Reduce the message or key size."}), 413


@app.get("/")
def home():
    """Show the single-page cipher interface."""
    return render_template("index.html")


@app.get("/healthz")
def health_check():
    """Provide a lightweight endpoint for hosting-platform health checks."""
    return jsonify({"status": "ok"})


@app.post("/api/cipher")
def run_cipher():
    """Encrypt or decrypt text using the selected cipher module."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Please send the cipher request as JSON."}), 400

    action = data.get("action")
    algorithm = data.get("algorithm")
    text = data.get("text")
    key = data.get("key", "")
    if action not in ("encrypt", "decrypt"):
        return jsonify({"error": "Choose Encrypt or Decrypt."}), 400
    if not isinstance(algorithm, str) or algorithm not in CIPHERS:
        return jsonify({"error": "Choose one of the listed ciphers."}), 400
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Enter some text before continuing."}), 400
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({"error": "Text must be 10,000 characters or fewer."}), 400
    if not isinstance(key, str):
        return jsonify({"error": "The key must be entered as text."}), 400
    if len(key) > MAX_KEY_LENGTH:
        return jsonify({"error": "Key must be 50,000 characters or fewer."}), 400
    try:
        cipher = CIPHERS[algorithm]
        if action == "encrypt":
            result = cipher.encrypt(text, key)
        else:
            result = cipher.decrypt(text, key)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"result": result})


if __name__ == "__main__":
    app.run()
