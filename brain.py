"""
Ram Assistant Bot — brain (multi-brain, sab optional)

Primary: Gemini (GEMINI_API_KEY, free tier) — pehle se live hai.
Optional (sirf tab jab env key set ho — key na ho to wo brain chupchaap
skip hota hai, bot kabhi crash nahi karta):
  DeepSeek  (DEEPSEEK_API_KEY,  model deepseek-chat)
  OpenAI    (OPENAI_API_KEY,    model gpt-4o-mini)
  Anthropic (ANTHROPIC_API_KEY, model claude-3-5-haiku-20241022)

Order: Gemini -> DeepSeek -> OpenAI -> Anthropic. Pehla working
brain jeetta hai. DeepSeek/OpenAI/Anthropic keys PAID hote hain —
Ram ko khud kharidne hain, ye bot kabhi khud account/key nahi banata.

Sirf stdlib urllib use hota hai — koi naya heavy SDK nahi.
Koi bhi call fail ho (network, quota, galat key) to None milta hai
aur agla brain try hota hai; sab fail hon to bot knowledge-base /
skills jawab par wapas aa jata hai.

Key kabhi code me mat likho. Keys kaise milein (README.md dekho):
  Gemini:    https://aistudio.google.com (FREE)
  DeepSeek:  https://platform.deepseek.com (paid)
  OpenAI:    https://platform.openai.com/api-keys (paid)
  Anthropic: https://console.anthropic.com (paid)
"""

import json
import os
import urllib.error
import urllib.request

# --- Gemini (primary, free) ---
MODEL = "gemini-2.0-flash"
_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{MODEL}:generateContent"
)

# --- Optional brains (paid, sirf key set ho to) ---
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"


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


def build_chat_messages(user_text, skill=None, kb_summary=""):
    """Chat-style brains (DeepSeek/OpenAI/Anthropic) ke liye
    (system, user) messages. Gemini wale build_prompt jaisi hi
    jaankari, bas alag format me."""
    system = (
        "Tum Ram Mahadev ke personal assistant ho. Hinglish me jawab do, "
        "chhota aur seedha (2-4 lines, zyada lamba nahi). "
        "Ram ke kaam: Good Morning Kids (blog + free tools), Stickman "
        "What If + Stickman Mindset + LittleMRhymes YouTube channels, "
        "Truelancer/Fiverr/Upwork, TeePublic/Redbubble/Payhip, "
        "AI Force League (Salesforce). "
        "Galat fact mat banao. Agar pata na ho to seedha keh do "
        "'mujhe ye nahi pata, Muse ko note kar diya'."
    )
    user_parts = []
    if kb_summary:
        user_parts.append(
            "Taza status (ye facts sahi hain, inhe mat badlo):\n" + kb_summary
        )
    if skill:
        user_parts.append(
            "Ram ki sikhayi hui skill '"
            + skill["name"]
            + "' — iske instructions follow karo:\n"
            + skill.get("instructions", "")
        )
    user_parts.append("Ram ka sawal: " + user_text)
    return system, "\n\n".join(user_parts)


# --- Key checks ---


def has_key():
    """GEMINI_API_KEY set hai ya nahi — bot ko batane ke liye, taaki
    key na ho to Ram ko seedha bataya ja sake (chupchaap fail nahi)."""
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def has_deepseek_key():
    return bool(os.environ.get("DEEPSEEK_API_KEY", "").strip())


def has_openai_key():
    return bool(os.environ.get("OPENAI_API_KEY", "").strip())


def has_anthropic_key():
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())


def has_any_brain():
    """Koi bhi brain ON hai ya nahi."""
    return bool(active_brains())


def _model(env_name, default):
    return os.environ.get(env_name, "").strip() or default


def active_brains():
    """Kaun se brains ON hain — [(name, model), ...] order me.
    Sirf wahi jinki env key set hai."""
    out = []
    if has_key():
        out.append(("Gemini", MODEL))
    if has_deepseek_key():
        out.append(("DeepSeek", _model("DEEPSEEK_MODEL", "deepseek-chat")))
    if has_openai_key():
        out.append(("OpenAI", _model("OPENAI_MODEL", "gpt-4o-mini")))
    if has_anthropic_key():
        out.append(("Anthropic", _model("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022")))
    return out


# --- Low-level HTTP (stdlib only) ---


def _post_json(url, payload, headers, timeout=25):
    """POST JSON, JSON jawab parse karo. Koi bhi error par exception."""
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_gemini_text(data):
    candidates = data.get("candidates") or []
    if not candidates:
        return None
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    return text or None


def _extract_chat_text(data):
    choices = data.get("choices") or []
    if not choices:
        return None
    text = ((choices[0].get("message") or {}).get("content") or "").strip()
    return text or None


# --- Per-brain calls (sab None dete hain agar key nahi / call fail) ---


def _call_gemini_raw(prompt, timeout=25):
    if not has_key():
        return None
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    try:
        data = _post_json(
            _API_URL + "?key=" + key,
            {"contents": [{"parts": [{"text": prompt}]}]},
            {"Content-Type": "application/json"},
            timeout,
        )
        return _extract_gemini_text(data)
    except Exception:
        return None


def _call_chat_api(url, key, model, system, user, timeout=25):
    """OpenAI-compatible chat API — DeepSeek aur OpenAI dono ke liye."""
    try:
        data = _post_json(
            url,
            {
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0.7,
            },
            {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + key,
            },
            timeout,
        )
        return _extract_chat_text(data)
    except Exception:
        return None


def _call_anthropic(key, model, system, user, timeout=25):
    try:
        data = _post_json(
            ANTHROPIC_API_URL,
            {
                "model": model,
                "max_tokens": 1024,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            },
            {
                "Content-Type": "application/json",
                "x-api-key": key,
                "anthropic-version": ANTHROPIC_VERSION,
            },
            timeout,
        )
        blocks = data.get("content") or []
        text = "".join(
            b.get("text", "") for b in blocks if b.get("type") == "text"
        ).strip()
        return text or None
    except Exception:
        return None


# --- Public API ---


def answer_with_gemini(user_text, skill=None, kb_summary=""):
    """Gemini se jawab lo, ya None (key nahi hai / call fail)."""
    return _call_gemini_raw(build_prompt(user_text, skill, kb_summary))


def answer_with_deepseek(user_text, skill=None, kb_summary=""):
    if not has_deepseek_key():
        return None
    system, user = build_chat_messages(user_text, skill, kb_summary)
    return _call_chat_api(
        DEEPSEEK_API_URL,
        os.environ.get("DEEPSEEK_API_KEY", "").strip(),
        _model("DEEPSEEK_MODEL", "deepseek-chat"),
        system,
        user,
    )


def answer_with_openai(user_text, skill=None, kb_summary=""):
    if not has_openai_key():
        return None
    system, user = build_chat_messages(user_text, skill, kb_summary)
    return _call_chat_api(
        OPENAI_API_URL,
        os.environ.get("OPENAI_API_KEY", "").strip(),
        _model("OPENAI_MODEL", "gpt-4o-mini"),
        system,
        user,
    )


def answer_with_anthropic(user_text, skill=None, kb_summary=""):
    if not has_anthropic_key():
        return None
    system, user = build_chat_messages(user_text, skill, kb_summary)
    return _call_anthropic(
        os.environ.get("ANTHROPIC_API_KEY", "").strip(),
        _model("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022"),
        system,
        user,
    )


def answer(user_text, skill=None, kb_summary=""):
    """Multi-brain: Gemini -> DeepSeek -> OpenAI -> Anthropic.
    Pehla working brain jeetta hai; sab fail hon to None."""
    system, user = build_chat_messages(user_text, skill, kb_summary)
    text = _call_gemini_raw(system + "\n\n" + user)
    if text:
        return text
    if has_deepseek_key():
        text = _call_chat_api(
            DEEPSEEK_API_URL,
            os.environ.get("DEEPSEEK_API_KEY", "").strip(),
            _model("DEEPSEEK_MODEL", "deepseek-chat"),
            system,
            user,
        )
        if text:
            return text
    if has_openai_key():
        text = _call_chat_api(
            OPENAI_API_URL,
            os.environ.get("OPENAI_API_KEY", "").strip(),
            _model("OPENAI_MODEL", "gpt-4o-mini"),
            system,
            user,
        )
        if text:
            return text
    if has_anthropic_key():
        text = _call_anthropic(
            os.environ.get("ANTHROPIC_API_KEY", "").strip(),
            _model("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022"),
            system,
            user,
        )
        if text:
            return text
    return None


def answer_raw(prompt, system=None):
    """Custom prompt (jaise /code, /video ke liye) — multi-brain order
    me try karo. system na do to default assistant system use hota hai."""
    system = system or (
        "Tum Ram Mahadev ke personal assistant ho. "
        "Hinglish me jawab do, seedha aur kaam ka."
    )
    text = _call_gemini_raw(system + "\n\n" + prompt)
    if text:
        return text
    if has_deepseek_key():
        text = _call_chat_api(
            DEEPSEEK_API_URL,
            os.environ.get("DEEPSEEK_API_KEY", "").strip(),
            _model("DEEPSEEK_MODEL", "deepseek-chat"),
            system,
            prompt,
        )
        if text:
            return text
    if has_openai_key():
        text = _call_chat_api(
            OPENAI_API_URL,
            os.environ.get("OPENAI_API_KEY", "").strip(),
            _model("OPENAI_MODEL", "gpt-4o-mini"),
            system,
            prompt,
        )
        if text:
            return text
    if has_anthropic_key():
        text = _call_anthropic(
            os.environ.get("ANTHROPIC_API_KEY", "").strip(),
            _model("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022"),
            system,
            prompt,
        )
        if text:
            return text
    return None
