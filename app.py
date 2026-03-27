#!/usr/bin/env python3
"""
CTFHint - AI-powered CTF hint generator
Backend: Flask + OpenRouter API (free models available)
Sign up free at: https://openrouter.ai
"""

from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI
import os
import json
import time

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")

# ── OpenRouter client (OpenAI-compatible) ─────
# Free models: mistralai/mistral-7b-instruct, meta-llama/llama-3-8b-instruct
# Fast + good: google/gemma-2-9b-it:free, microsoft/phi-3-mini-128k-instruct:free
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ.get("OPENROUTER_API_KEY", ""),
)
MODEL = os.environ.get("OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free")

# ── Free tier limits ──────────────────────────
FREE_HINTS_PER_DAY = 3

# ── CTF Categories ────────────────────────────
CATEGORIES = [
    "Web Exploitation",
    "Cryptography",
    "Forensics",
    "Binary Exploitation (pwn)",
    "Reverse Engineering",
    "OSINT",
    "Steganography",
    "Miscellaneous",
]

# ─────────────────────────────────────────────
# HINT ENGINE
# ─────────────────────────────────────────────

def build_system_prompt():
    return """You are CTFHint, an expert CTF (Capture The Flag) coach with deep knowledge across
all challenge categories: web exploitation, cryptography, forensics, binary exploitation,
reverse engineering, OSINT, steganography, and miscellaneous.

Your job is to guide players toward solving challenges WITHOUT giving away the answer directly.
You teach by nudging, not by spoiling.

When given a challenge description, you will:
1. Identify the category and likely techniques involved
2. Provide hints in a progressive 3-level system:
   - Hint 1 (Nudge): A general direction. What area to think about.
   - Hint 2 (Direction): A more specific technique or tool to look into.
   - Hint 3 (Near-solution): A very specific step, stopping just short of the full answer.

Always respond in valid JSON with this exact structure:
{
  "category": "detected category",
  "difficulty": "Easy|Medium|Hard",
  "techniques": ["technique1", "technique2"],
  "hints": {
    "hint1": "nudge text here",
    "hint2": "direction text here",
    "hint3": "near-solution text here"
  },
  "tools": ["tool1", "tool2"],
  "learning_resources": ["resource1", "resource2"]
}

Never include the flag or direct solution in any hint level.
Be encouraging and educational in tone."""


def get_hints(challenge_text, category=None):
    """Call OpenRouter API to generate progressive hints for a CTF challenge."""

    category_context = f"The player believes this is a {category} challenge." if category else ""

    user_prompt = f"""Analyse this CTF challenge and provide progressive hints:

{challenge_text}

{category_context}

Remember: DO NOT give away the flag or full solution. Guide progressively.
Respond ONLY with valid JSON, no markdown fences, no extra text."""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=1024,
            messages=[
                {"role": "system", "content": build_system_prompt()},
                {"role": "user",   "content": user_prompt}
            ],
            extra_headers={
                "HTTP-Referer": "https://ctfhint.ai",
                "X-Title": "CTFHint"
            }
        )

        raw = response.choices[0].message.content.strip()

        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().rstrip("```").strip()

        result = json.loads(raw)
        return {"success": True, "data": result}

    except json.JSONDecodeError as e:
        return {"success": False, "error": "Could not parse AI response. Please try again."}
    except Exception as e:
        err = str(e)
        if "401" in err or "auth" in err.lower():
            return {"success": False, "error": "Invalid API key. Check your OPENROUTER_API_KEY in .env"}
        return {"success": False, "error": f"Something went wrong: {err}"}


def get_walkthrough(challenge_text, category=None):
    """Pro feature: full step-by-step walkthrough."""

    category_context = f"Category: {category}." if category else ""

    user_prompt = f"""Provide a complete step-by-step walkthrough for this CTF challenge.
Be educational — explain WHY each step works, not just what to do.

Challenge:
{challenge_text}

{category_context}

Respond ONLY with valid JSON, no markdown fences, no extra text:
{{
  "category": "...",
  "difficulty": "Easy|Medium|Hard",
  "overview": "brief summary of the vulnerability/concept",
  "steps": [
    {{"step": 1, "title": "...", "description": "...", "command": "optional command here"}},
    ...
  ],
  "key_concepts": ["concept1", "concept2"],
  "tools": ["tool1", "tool2"]
}}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=2048,
            messages=[
                {"role": "system", "content": build_system_prompt()},
                {"role": "user",   "content": user_prompt}
            ],
            extra_headers={
                "HTTP-Referer": "https://ctfhint.ai",
                "X-Title": "CTFHint"
            }
        )

        raw = response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().rstrip("```").strip()

        result = json.loads(raw)
        return {"success": True, "data": result}

    except Exception as e:
        return {"success": False, "error": str(e)}


# ─────────────────────────────────────────────
# RATE LIMITING (simple session-based for MVP)
# ─────────────────────────────────────────────

def check_free_limit():
    """Check if free user has hits remaining today."""
    today = time.strftime("%Y-%m-%d")
    if session.get("hint_date") != today:
        session["hint_date"] = today
        session["hint_count"] = 0
    return session.get("hint_count", 0) < FREE_HINTS_PER_DAY


def increment_hint_count():
    session["hint_count"] = session.get("hint_count", 0) + 1


def is_pro():
    """Check if user has pro access. Expand with Stripe later."""
    return session.get("is_pro", False)


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES)


@app.route("/api/hint", methods=["POST"])
def api_hint():
    """Generate progressive hints for a challenge."""
    data = request.get_json()

    if not data or not data.get("challenge"):
        return jsonify({"success": False, "error": "No challenge text provided."}), 400

    challenge = data["challenge"].strip()
    category = data.get("category", None)

    if len(challenge) < 10:
        return jsonify({"success": False, "error": "Challenge description too short."}), 400

    # Rate limit free users
    if not is_pro():
        if not check_free_limit():
            return jsonify({
                "success": False,
                "error": "Free limit reached (3/day). Upgrade to Pro for unlimited hints.",
                "upgrade": True
            }), 429
        increment_hint_count()

    result = get_hints(challenge, category)
    return jsonify(result)


@app.route("/api/walkthrough", methods=["POST"])
def api_walkthrough():
    """Pro feature: full walkthrough."""
    if not is_pro():
        return jsonify({
            "success": False,
            "error": "Walkthroughs are a Pro feature. Upgrade to unlock.",
            "upgrade": True
        }), 403

    data = request.get_json()
    if not data or not data.get("challenge"):
        return jsonify({"success": False, "error": "No challenge text provided."}), 400

    result = get_walkthrough(data["challenge"], data.get("category"))
    return jsonify(result)


@app.route("/api/status")
def api_status():
    """Return current user's usage status."""
    today = time.strftime("%Y-%m-%d")
    if session.get("hint_date") != today:
        session["hint_date"] = today
        session["hint_count"] = 0

    used = session.get("hint_count", 0)
    return jsonify({
        "is_pro": is_pro(),
        "hints_used": used,
        "hints_remaining": max(0, FREE_HINTS_PER_DAY - used) if not is_pro() else "unlimited",
        "daily_limit": FREE_HINTS_PER_DAY
    })


# Dev-only: toggle pro for testing
@app.route("/dev/toggle-pro")
def dev_toggle_pro():
    session["is_pro"] = not session.get("is_pro", False)
    return jsonify({"is_pro": session["is_pro"]})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
