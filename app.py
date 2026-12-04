
"""
app.py
Flask application entry point for Multi-Provider AI Content Generator.

Supported providers:
    - Gemini
    - OpenRouter
    - Groq
    - OpenAI

Security:
    - API keys are loaded exclusively from .env.
    - No API keys are hardcoded or returned in HTTP responses.
    - Startup validation checks the selected provider's API key.
    - Error responses do not expose API keys or stack traces.
"""

import os
import sys

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from services.generator import generate_all_content


# ── Load environment variables ────────────────────────────
# Must happen before any os.getenv() call.
load_dotenv()


# ── Supported AI providers ─────────────────────────────────
PROVIDER_KEYS = {
    "gemini": "GEMINI_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "groq": "GROQ_API_KEY",
    "openai": "OPENAI_API_KEY"
}


# ── Startup API key validation ─────────────────────────────
def _validate_api_key() -> None:
    """
    Validate the API key for the selected AI provider.

    Exits immediately if the provider is unsupported
    or its API key is missing.
    """

    provider = os.getenv(
        "AI_PROVIDER", "openrouter"
    ).strip().lower()

    # Check whether the provider is supported.
    if provider not in PROVIDER_KEYS:
        print("\n" + "=" * 60)
        print(f"  [ERROR] Unsupported AI provider: {provider}")
        print("=" * 60)
        print("  Supported providers:")
        print("  - gemini")
        print("  - openrouter")
        print("  - groq")
        print("  - openai")
        print("=" * 60 + "\n")
        sys.exit(1)

    # Get the environment variable for the selected provider.
    key_name = PROVIDER_KEYS[provider]
    api_key = os.getenv(key_name, "").strip()

    if not api_key:
        print("\n" + "=" * 60)
        print(f"  [ERROR] {key_name} is not configured!")
        print("=" * 60)
        print("  To fix this:")
        print("  1. Open your project's .env file.")
        print(f"  2. Add {key_name}=your_actual_api_key")
        print("  3. Save the file and restart the server.")
        print("=" * 60 + "\n")
        sys.exit(1)

    print(f"\n[OK] Provider selected: {provider}")
    print("[OK] API key detected and validated (value hidden)")


# Validate once before starting Flask.
_validate_api_key()


# ── Flask application ─────────────────────────────────────
app = Flask(__name__)


# ── Home route ─────────────────────────────────────────────
@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html")


# ── Health check route ─────────────────────────────────────
@app.route("/health")
def health():
    """
    GET /health

    Returns:
        Application status
        Selected AI provider
        Whether its API key is configured

    Never exposes the API key.
    """

    provider = os.getenv(
        "AI_PROVIDER", "openrouter"
    ).strip().lower()

    key_name = PROVIDER_KEYS.get(provider)

    key_configured = bool(
        os.getenv(key_name, "").strip()
    ) if key_name else False

    return jsonify({
        "status": "ok" if key_configured else "misconfigured",
        "provider": provider,
        "api_key_set": key_configured
    }), 200 if key_configured else 503


# ── Content generation route ──────────────────────────────
@app.route("/generate", methods=["POST"])
def generate():
    """
    POST /generate

    Request JSON:
        {
            "topic": "Artificial Intelligence"
        }

    Response JSON:
        {
            "blog": "...",
            "linkedin_post": "...",
            "summary": "..."
        }

    Uses the provider selected through AI_PROVIDER in .env.
    """

    data = request.get_json(silent=True)

    # ── Input validation ───────────────────────────────────
    if not data or not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be valid JSON."
        }), 400

    topic = data.get("topic", "")

    if not isinstance(topic, str) or not topic.strip():
        return jsonify({
            "error": "Please provide a non-empty topic."
        }), 400

    topic = topic.strip()

    if len(topic) < 3:
        return jsonify({
            "error": "Topic is too short. Please be more descriptive."
        }), 400

    if len(topic) > 300:
        return jsonify({
            "error": "Topic is too long (max 300 characters)."
        }), 400

    # ── Generate content ───────────────────────────────────
    try:
        content = generate_all_content(topic)

        return jsonify(content), 200

    except ValueError as exc:
        # Configuration errors, such as a missing API key.
        print(f"Configuration error: {exc}")

        return jsonify({
            "error": str(exc)
        }), 500

    except Exception as exc:
        exc_type = type(exc).__name__

        provider = os.getenv(
            "AI_PROVIDER", "openrouter"
        ).strip().lower()

        # Log only the exception type, never the API key.
        print(
            f"Generation failed for {provider}: {exc_type}"
        )

        if exc_type == "AuthenticationError":
            return jsonify({
                "error": "Invalid API key. Check your .env file."
            }), 401

        if exc_type == "RateLimitError":
            return jsonify({
                "error": "API rate limit reached. Please try again later."
            }), 429

        if exc_type in (
            "APIConnectionError",
            "APITimeoutError"
        ):
            return jsonify({
                "error": "Could not connect to the AI provider. Check your internet connection."
            }), 503

        return jsonify({
            "error": "Content generation failed. Please try again."
        }), 500


# ── Application entry point ───────────────────────────────
if __name__ == "__main__":

    port = int(os.getenv("PORT", 5000))

    debug = (
        os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )

    provider = os.getenv(
        "AI_PROVIDER", "openrouter"
    ).strip().lower()

    print(f"\nServer running with {provider} provider.")
    print(f"URL: http://127.0.0.1:{port}\n")

    app.run(
        host="127.0.0.1",
        port=port,
        debug=debug
    )
