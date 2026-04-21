"""
generator.py
AI Content Generation Service using OpenAI API.
"""

import json
import os
import google.generativeai as genai


def _parse_content(text: str) -> dict:
    """
    Splits the AI response into blog, linkedin_post, and summary using markers.
    Expects markers: 'BLOG:', 'LINKEDIN:', 'SUMMARY:'
    """
    content = {"blog": "", "linkedin_post": "", "summary": ""}
    
    # We use markers to find the boundaries
    markers = [
        ("BLOG:", "blog"),
        ("LINKEDIN:", "linkedin_post"),
        ("SUMMARY:", "summary")
    ]
    
    # Find all marker positions
    positions = []
    for marker, key in markers:
        idx = text.find(marker)
        if idx != -1:
            positions.append((idx, marker, key))
    
    # Sort by their appearance in text
    positions.sort()
    
    for i in range(len(positions)):
        idx, marker, key = positions[i]
        start_idx = idx + len(marker)
        # End index is the start of the next marker, or end of string
        end_idx = positions[i+1][0] if i + 1 < len(positions) else len(text)
        
        # Clean up the extracted text
        extracted = text[start_idx:end_idx].strip()
        content[key] = extracted

    return content


def generate_all_content(topic: str) -> dict:
    """
    Generate blog, LinkedIn post, and summary for a given topic in a single API call.
    Uses gemini-2.5-flash model only.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in the environment.")
    
    genai.configure(api_key=api_key)

    combined_prompt = f"""Generate the following content for the topic: {topic}

1. Blog Article (300–500 words)
2. LinkedIn Post (professional and engaging)
3. Summary (3–5 bullet points)

Format STRICTLY as:

BLOG:
<content>

LINKEDIN:
<content>

SUMMARY:
- point 1
- point 2
- point 3"""

    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(combined_prompt)
        raw_text = response.text
        
        content = _parse_content(raw_text)
        
        # If parsing completely fails, return raw text safely
        if not any(content.values()):
            return {
                "blog": raw_text,
                "linkedin_post": "",
                "summary": ""
            }
            
        return content
    except Exception:
        raise Exception("Content generation failed. Please try again.")

