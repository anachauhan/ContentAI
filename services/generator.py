
"""
generator.py
Multi-provider AI Content Generation Service.

Supported providers:
- Gemini
- OpenRouter
- Groq
- OpenAI
"""

import os
from openai import OpenAI
from google import genai


# OpenAI-compatible provider configurations
PROVIDER_CONFIG = {
    "openrouter": {
        "api_key_env": "OPENROUTER_API_KEY",
        "base_url": "https://openrouter.ai/api/v1",
        "default_model": "openrouter/free"
    },
    "groq": {
        "api_key_env": "GROQ_API_KEY",
        "base_url": "https://api.groq.com/openai/v1",
        "default_model": ""
    },
    "openai": {
        "api_key_env": "OPENAI_API_KEY",
        "base_url": None,
        "default_model": ""
    }
}


def _parse_content(text: str) -> dict:
    """Split the response into three content sections."""

    content = {
        "blog": "",
        "linkedin_post": "",
        "summary": ""
    }

    markers = [
        ("BLOG:", "blog"),
        ("LINKEDIN:", "linkedin_post"),
        ("SUMMARY:", "summary")
    ]

    positions = []

    for marker, key in markers:
        idx = text.find(marker)

        if idx != -1:
            positions.append((idx, marker, key))

    positions.sort()

    for i, (idx, marker, key) in enumerate(positions):
        start_idx = idx + len(marker)

        end_idx = (
            positions[i + 1][0]
            if i + 1 < len(positions)
            else len(text)
        )

        content[key] = text[start_idx:end_idx].strip()

    return content


def _build_prompt(topic: str) -> str:
    """Create the common prompt used by every provider."""

    return f"""Generate the following content for the topic: {topic}

            1. Blog Article (300-500 words)
            2. LinkedIn Post (professional and engaging)
            3. Summary (3-5 bullet points)

            Format STRICTLY as:

            BLOG:
            <content>

            LINKEDIN:
            <content>

            SUMMARY:
            - point 1
            - point 2
            - point 3"""


def _generate_with_openai_compatible(
    provider: str,
    prompt: str
) -> str:
    """Generate content using OpenAI-compatible APIs."""

    config = PROVIDER_CONFIG[provider]

    api_key = os.getenv(config["api_key_env"], "").strip()

    if not api_key:
        raise ValueError(
            f"{config['api_key_env']} is not set in .env"
        )

    model = os.getenv(
        "AI_MODEL",
        config["default_model"]
    ).strip()

    if not model:
        raise ValueError(
            f"Please configure AI_MODEL for {provider} in .env"
        )

    client_options = {
        "api_key": api_key
    }

    if config["base_url"]:
        client_options["base_url"] = config["base_url"]

    client = OpenAI(**client_options)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content or ""


def _generate_with_gemini(prompt: str) -> str:
    """Generate content using Google's Gemini API."""

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in .env")

    model = os.getenv(
        "AI_MODEL",
        "gemini-2.5-flash"
    ).strip()

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return response.text or ""


def generate_all_content(topic: str) -> dict:
    """
    Generate blog, LinkedIn post and summary
    using the provider selected in .env.
    """

    provider = os.getenv(
        "AI_PROVIDER",
        "openrouter"
    ).strip().lower()

    prompt = _build_prompt(topic)

    try:
        if provider == "gemini":
            raw_text = _generate_with_gemini(prompt)

        elif provider in PROVIDER_CONFIG:
            raw_text = _generate_with_openai_compatible(
                provider,
                prompt
            )

        else:
            raise ValueError(
                f"Unsupported AI provider: {provider}"
            )

        if not raw_text.strip():
            raise RuntimeError("The API returned an empty response.")

        content = _parse_content(raw_text)

        if not any(content.values()):
            return {
                "blog": raw_text,
                "linkedin_post": "",
                "summary": ""
            }

        return content

    except ValueError:
        raise

    except Exception as exc:
        print(
            f"AI generation failed ({provider}): "
            f"{type(exc).__name__}"
        )

        raise RuntimeError(
            "Content generation failed. Please try again."
        ) from exc
