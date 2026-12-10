"""
Ram Assistant Bot — brain (optional, free Gemini)

GEMINI_API_KEY env var set ho to Google Gemini free tier
(gemini-2.0-flash) se jawab banata hai. Key na ho, ya call fail ho
(network, quota, galat key — kuch bhi), to None wapas karta hai aur
bot chupchaap purane knowledge-base/skills jawab par wapas aa jata
hai. Koi error Ram ko nahi dikhta.

Sirf stdlib urllib use hota hai — koi naya heavy SDK nahi.

Key kabhi code me mat likho. Free key kaise mile:
  1. https://aistudio.google.com kholo, Google account se sign in karo
  2. "Get API key" -> "Create API key" (free tier)
  3. .env me GEMINI_API_KEY=<key> daalo (PC), ya Render env vars me
     add karo. Key kisi ko mat bhejo, chat me mat likho.
"""

import json
import os
import urllib.error
import urllib.request

MODEL = "gemini-2.0-flash"
_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{MODEL}:generateContent"
)


def build_prompt(user_text, skill=None, kb_summary=""):
    """Gemini ko bhejne wala prompt — Ram ka context + skill + sawal."""
    parts = [
        "Tum Ram Mahadev ke personal assistant ho. Hinglish me jawab do, "
        "chhota aur seedha (2-4 lines, zyada lamba nahi).",
        "Ram ke kaam: Good Morning Kids (blog + free tools), Stickman "
        "What If + Stickman Mindset + LittleMRhymes YouTube channels, "
        "Truelancer/Fiverr/Upwork, TeePublic/Redbubble/Payhip, "
        "AI Force League (Salesforce).",
    ]
    if kb_summary:
        parts.append("Taza status (ye facts sahi hain, inhe mat badlo):\n" + kb_summary)
    if skill:
        parts.append(
            "Ram ki sikhayi hui skill '"
            + skill["name"]
            + "' — iske instructions follow karo:\n"
            + skill.get("instructions", "")
        )
    parts.append("Ram ka sawal: " + user_text)
    parts.append(
        "Galat fact mat banao. Agar pata na ho to seedha keh do "
        "'mujhe ye nahi pata, Muse ko note kar diya'."
    )
    return "\n\n".join(parts)


def has_key():
    """GEMINI_API_KEY set hai ya nahi — bot ko batane ke liye, taaki
    key na ho to Ram ko seedha bataya ja sake (chupchaap fail nahi)."""
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def answer_with_gemini(user_text, skill=None, kb_summary=""):
    """Gemini se jawab lo, ya None (key nahi hai / call fail)."""
    if not has_key():
        return None
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    try:
        body = json.dumps(
            {"contents": [{"parts": [{"text": build_prompt(user_text, skill, kb_summary)}]}]}
        ).encode("utf-8")
        req = urllib.request.Request(
            _API_URL + "?key=" + key,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if not candidates:
            return None
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None
    except Exception:
        # Koi bhi failure — network, quota, galat key — silent fallback.
        return None
