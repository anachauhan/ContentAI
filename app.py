"""
app.py
Flask application entry point for AI Content Generator.

Security:
  - API key is loaded exclusively from .env via python-dotenv.
  - No secrets are ever hardcoded or returned in HTTP responses.
  - Startup validation exits immediately with a clear message if the key
    is missing, preventing silent failures.
"""

import os
import sys

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from services.generator import generate_all_content

# ── Load environment variables from .env ──────────────────
# Must happen before any os.getenv() call.
load_dotenv()


# ── Startup API key validation ────────────────────────────
def _validate_api_key() -> None:
    """
    Check that GEMINI_API_KEY is present and non-empty.
    Exits with a clear, actionable message if it is missing.
    The key value is NEVER printed or logged.
    """
    key = os.getenv("GEMINI_API_KEY", "").strip()

    if not key:
        print("\n" + "=" * 60)
        print("  [ERROR] GEMINI_API_KEY is not set!")
        print("=" * 60)
        print("  To fix this:")
        print("  1. Open (or create) the file:  ai_content_app/.env")
        print("  2. Add the following line:")
        print("       GEMINI_API_KEY=AIza...your-real-key...")
        print("  3. Save and restart the server.")
        print()
        print("  You can get a key at: https://aistudio.google.com/app/apikey")
        print("=" * 60 + "\n")
        sys.exit(1)

_validate_api_key()   # ← runs once at startup; exits before Flask starts if key is bad


# ── Flask app ─────────────────────────────────────────────
app = Flask(__name__)


@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html")


@app.route("/health")
def health():
    """
    GET /health — lightweight readiness probe.
    Returns whether the API key is configured (not its value).
    Safe to expose; never reveals the key.
    """
    key_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())
    return jsonify({
        "status": "ok" if key_configured else "misconfigured",
        "api_key_set": key_configured,
    }), 200 if key_configured else 503


@app.route("/generate", methods=["POST"])
def generate():
    """
    POST /generate
    Body (JSON): { "topic": "<user topic>" }
    Returns:     { "blog": "...", "linkedin_post": "...", "summary": "..." }

    Error responses never include the API key or internal stack traces.
    """
    data = request.get_json(silent=True)

    # ── Input validation ──────────────────────────────────
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON."}), 400

    topic = data.get("topic", "")
    if not isinstance(topic, str) or not topic.strip():
        return jsonify({"error": "Please provide a non-empty topic."}), 400

    topic = topic.strip()

    if len(topic) < 3:
        return jsonify({"error": "Topic is too short. Please be more descriptive."}), 400

    if len(topic) > 300:
        return jsonify({"error": "Topic is too long (max 300 characters)."}), 400

    # ── Generate content ──────────────────────────────────
    try:
        content = generate_all_content(topic)
        return jsonify(content), 200

    except ValueError as exc:
        # Raised when API key is missing inside generator (safety net)
        return jsonify({"error": str(exc)}), 500

    except Exception as exc:
        exc_type = type(exc).__name__
        exc_msg  = str(exc)

        # Basic error mapping for Gemini/API errors
        if "APIKey" in exc_type or "API key" in exc_msg:
            return jsonify({
                "error": "Invalid API key. Check your .env file and restart the server."
            }), 401

        if "ResourceExhausted" in exc_type or "Quota" in exc_msg or "rate limit" in exc_msg.lower() or "429" in exc_msg:
            return jsonify({
                "error": "Gemini API rate limit reached or quota exceeded. Please wait a moment and try again."
            }), 429

        if "ServiceUnavailable" in exc_type or "connection" in exc_msg.lower():
            return jsonify({
                "error": "Could not reach the Gemini API. Check your internet connection."
            }), 503

        if "Content generation failed. Please try again." in exc_msg:
            return jsonify({"error": exc_msg}), 500

        # Generic fallback — message only, no stack trace exposed to client
        return jsonify({"error": f"An error occurred: {exc_msg}"}), 500


# ── Entry point ───────────────────────────────────────────
if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    print(f"\n[OK] API key detected and validated (value hidden)")
    print(f"Server running at http://127.0.0.1:{port}\n")
    app.run(host="0.0.0.0",debug=debug, port=port)
