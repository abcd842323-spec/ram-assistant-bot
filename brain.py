"""
Ram Assistant Bot — brain (multi-brain, sab optional)

Primary: Gemini (GEMINI_API_KEY, free tier) — pehle se live hai.
FREE brains (koi card nahi, free key ya bina key ke):
  Groq       (GROQ_API_KEY,      model openai/gpt-oss-120b — free tier:
              30 req/min, 1,000 req/day, 8,000 tokens/min — console.groq.com)
  OpenRouter (OPENROUTER_API_KEY, model openrouter/free — free models only:
              20 req/min, 50 req/day bina credits ke — openrouter.ai)
  Pollinations (koi key NAHI chahiye — text.pollinations.ai, free:
              1 request per 45 sec per IP, max 100 replies/day,
              replies max ~1,500 tokens, best-effort)
SKIPPED: Hugging Face Inference API — Oct/Nov 2026 se free accounts ko
  koi inference credit nahi milta (calls HTTP 402 fail hote hain);
  isliye HF ko brain ke roop me wire NAHI kiya (README.md dekho).
OPTIONAL self-hosted proxy (sirf tab jab env set ho):
  LiteLLM proxy (LITELLM_BASE_URL, jaise http://localhost:4000) —
  OpenAI-compatible /chat/completions endpoint. Apne server par
  LiteLLM chalakar uske peeche koi bhi model (free Gemini/Groq keys
  ya paid keys) laga sakte ho; FreeLLMAPI ka local OpenAI-compatible
  endpoint bhi yahin point kar sakta hai (uski URL ke liye
  freellmapi-router skill dekho). Model LITELLM_MODEL env se aata hai
  (proxy ki config.yaml se match karna chahiye). Ye koi "free Claude"
  nahi banata — ChatGPT/Claude ka koi free API tier nahi hai; proxy
  ke peeche jo key/model lagayoge, usi ka bill/limit lagega.
NOT WIRED (server-side possible hi nahi):
  Puter — browser JS se chalta hai (400+ models, free account), isliye
  is bot ke server code se call nahi ho sakta; use karne ke liye
  puter-free-models skill dekho (browser me use karo).
Optional PAID brains (sirf tab jab env key set ho):
  DeepSeek  (DEEPSEEK_API_KEY,  model deepseek-chat)
  OpenAI    (OPENAI_API_KEY,    model gpt-4o-mini)
  Anthropic (ANTHROPIC_API_KEY, model claude-3-5-haiku-20241022)

Order: Gemini -> Groq -> OpenRouter -> LiteLLM (sirf set ho to) ->
Pollinations -> DeepSeek -> OpenAI -> Anthropic. Pehla working brain
jeetta hai. Keyed brains ke liye key chahiye; Pollinations bina key
ke last-resort fallback hai.
Paid keys Ram ko khud kharidne hain — ye bot kabhi khud account/key
nahi banata.

Sirf stdlib urllib use hota hai — koi naya heavy SDK nahi.
Koi bhi call fail ho (network, quota, galat key) to None milta hai
aur agla brain try hota hai; sab fail hon to bot knowledge-base /
skills jawab par wapas aa jata hai.

Key kabhi code me mat likho. Keys kaise milein (README.md dekho):
  Gemini:     https://aistudio.google.com (FREE)
  Groq:       https://console.groq.com (FREE, no card)
  OpenRouter: https://openrouter.ai/keys (FREE, no card)
  Pollinations: koi key nahi — https://text.pollinations.ai (FREE)
  DeepSeek:   https://platform.deepseek.com (paid)
  OpenAI:     https://platform.openai.com/api-keys (paid)
  Anthropic:  https://console.anthropic.com (paid)
"""

import json
import os
import urllib.error
import urllib.request

# --- Gemini (primary, free) ---
MODEL = os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.6-flash"
_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{MODEL}:generateContent"
)
# Primary model busy (503 high demand) ho to lite models try karo —
# free tier par lite models ka quota zyada aur bheed kam hoti hai.
GEMINI_FALLBACK_MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]


def _gemini_url(model):
    return (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )

# --- Optional brains (paid, sirf key set ho to) ---
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"

# --- FREE brains (koi card nahi) ---
# Groq: OpenAI-compatible chat API, free tier (no card).
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
# OpenRouter: sirf :free models — default router "openrouter/free"
# (models rotate karte hain, isliye router use karo, fixed ID nahi).
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
# Pollinations text: bina key ke, OpenAI-compatible endpoint.
# Free limits: 1 req/45 sec per IP, max 100 replies/day, replies ~1,500 tokens.
POLLINATIONS_API_URL = "https://text.pollinations.ai/openai"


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
        "'mujhe ye nahi pata' — kisi aur ko note karne ya jawab dene "
        "ka vaada mat karo."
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
        "'mujhe ye nahi pata' — kisi aur ko note karne ya jawab dene "
        "ka vaada mat karo."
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


def has_groq_key():
    """Groq free key set hai ya nahi (console.groq.com, no card)."""
    return bool(os.environ.get("GROQ_API_KEY", "").strip())


def has_openrouter_key():
    """OpenRouter free key set hai ya nahi (openrouter.ai/keys, no card)."""
    return bool(os.environ.get("OPENROUTER_API_KEY", "").strip())


# --- Optional self-hosted proxy: LiteLLM ---
# LiteLLM proxy (litellm, OpenAI-compatible): apne server par chalao,
# base URL env se aati hai. Key optional hai (proxy bina auth ke bhi
# chal sakta hai — local use ke liye). Model proxy ki config se match
# karna chahiye; default Gemini free route hai (Ram ke paas Gemini key
# pehle se hai).
LITELLM_CHAT_PATH = "/chat/completions"


def has_litellm():
    """LiteLLM proxy base URL set hai ya nahi."""
    return bool(os.environ.get("LITELLM_BASE_URL", "").strip())


def litellm_url():
    return os.environ.get("LITELLM_BASE_URL", "").strip().rstrip("/") + LITELLM_CHAT_PATH


def has_pollinations():
    """Pollinations text ko koi key nahi chahiye — hamesha available
    (free, rate-limited: 1 req/45 sec per IP, max 100/day)."""
    return True


def has_any_brain():
    """Koi keyed brain ON hai ya nahi (Pollinations ko count nahi karta —
    wo bina key ka last-resort fallback hai, /code aur /video jaise
    lambe kaam ke liye kaafi nahi)."""
    return bool(active_brains())


def _model(env_name, default):
    return os.environ.get(env_name, "").strip() or default


def active_brains():
    """Kaun se KEYED brains ON hain — [(name, model), ...] order me.
    Sirf wahi jinki env key set hai. Pollinations isme nahi hai —
    wo bina key ka fallback hai (brain_status_list me dikhta hai)."""
    out = []
    if has_key():
        out.append(("Gemini", MODEL))
    if has_groq_key():
        out.append(("Groq", _model("GROQ_MODEL", "openai/gpt-oss-120b")))
    if has_openrouter_key():
        out.append(("OpenRouter", _model("OPENROUTER_MODEL", "openrouter/free")))
    if has_litellm():
        out.append(("LiteLLM", _model("LITELLM_MODEL", "gemini/gemini-3.6-flash")))
    if has_deepseek_key():
        out.append(("DeepSeek", _model("DEEPSEEK_MODEL", "deepseek-chat")))
    if has_openai_key():
        out.append(("OpenAI", _model("OPENAI_MODEL", "gpt-4o-mini")))
    if has_anthropic_key():
        out.append(("Anthropic", _model("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022")))
    return out


def brain_status_list():
    """Saare brains (keyed + Pollinations) /brain display ke liye:
    [(name, model, active, note), ...]. Pollinations hamesha active
    hai (koi key nahi chahiye) — free fallback ke roop me."""
    keyed = dict(active_brains())
    rows = [
        ("Gemini", MODEL, "Gemini" in keyed, "FREE key (AI Studio)"),
        ("Groq", _model("GROQ_MODEL", "openai/gpt-oss-120b"),
         "Groq" in keyed, "FREE key, no card — 30/min, 1,000/day"),
        ("OpenRouter", _model("OPENROUTER_MODEL", "openrouter/free"),
         "OpenRouter" in keyed, "FREE key, no card — 20/min, 50/day"),
        ("LiteLLM", _model("LITELLM_MODEL", "gemini/gemini-3.6-flash"),
         "LiteLLM" in keyed,
         "OPTIONAL self-hosted proxy — set LITELLM_BASE_URL; free/paid proxy ke peeche wale model par depend karta hai"),
        ("Pollinations", "openai-fast",
         True, "FREE, no key — 1 req/45 sec, 100/day, best-effort"),
        ("DeepSeek", _model("DEEPSEEK_MODEL", "deepseek-chat"),
         "DeepSeek" in keyed, "PAID key"),
        ("OpenAI", _model("OPENAI_MODEL", "gpt-4o-mini"),
         "OpenAI" in keyed, "PAID key"),
        ("Anthropic", _model("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022"),
         "Anthropic" in keyed, "PAID key"),
    ]
    return rows


# --- Low-level HTTP (stdlib only) ---

def _log_brain_error(name, exc):
    """Brain call fail hone par wajah log karo (key kabhi log nahi hota)."""
    try:
        if isinstance(exc, urllib.error.HTTPError):
            body = exc.read().decode("utf-8", "replace")[:300]
            print(f"[brain] {name} HTTP {exc.code}: {body}", flush=True)
        else:
            print(f"[brain] {name} error: {type(exc).__name__}: {exc}", flush=True)
    except Exception:
        pass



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
    models = [MODEL] + [m for m in GEMINI_FALLBACK_MODELS if m != MODEL]
    for model in models:
        try:
            data = _post_json(
                _gemini_url(model) + "?key=" + key,
                {"contents": [{"parts": [{"text": prompt}]}]},
                {"Content-Type": "application/json"},
                timeout,
            )
            text = _extract_gemini_text(data)
            if text:
                return text
            print(f"[brain] Gemini {model}: khaali jawab", flush=True)
        except Exception as exc:
            _log_brain_error(f"Gemini {model}", exc)
    return None


def _call_chat_api(url, key, model, system, user, timeout=25, extra_headers=None):
    """OpenAI-compatible chat API — DeepSeek, OpenAI, Groq, OpenRouter
    sab ke liye. extra_headers: jaise OpenRouter ko HTTP-Referer chahiye."""
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + key,
    }
    if extra_headers:
        headers.update(extra_headers)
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
            headers,
            timeout,
        )
        return _extract_chat_text(data)
    except Exception as exc:
        _log_brain_error("chat-api " + url.split("/")[2], exc)
        return None


def _call_pollinations(system, user, timeout=35):
    """Pollinations text — bina key ke, OpenAI-compatible endpoint.
    Free limits: 1 req/45 sec per IP, max 100 replies/day, replies
    ~1,500 tokens. 402 (limit) ya koi bhi error par None."""
    try:
        data = _post_json(
            POLLINATIONS_API_URL,
            {
                "model": "openai",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0.7,
            },
            {"Content-Type": "application/json"},
            timeout,
        )
        return _extract_chat_text(data)
    except Exception as exc:
        _log_brain_error("Pollinations", exc)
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


def answer_with_groq(user_text, skill=None, kb_summary=""):
    """Groq free brain — key na ho to None."""
    if not has_groq_key():
        return None
    system, user = build_chat_messages(user_text, skill, kb_summary)
    return _call_chat_api(
        GROQ_API_URL,
        os.environ.get("GROQ_API_KEY", "").strip(),
        _model("GROQ_MODEL", "openai/gpt-oss-120b"),
        system,
        user,
    )


def answer_with_openrouter(user_text, skill=None, kb_summary=""):
    """OpenRouter free models — key na ho to None."""
    if not has_openrouter_key():
        return None
    system, user = build_chat_messages(user_text, skill, kb_summary)
    return _call_chat_api(
        OPENROUTER_API_URL,
        os.environ.get("OPENROUTER_API_KEY", "").strip(),
        _model("OPENROUTER_MODEL", "openrouter/free"),
        system,
        user,
        extra_headers={
            "HTTP-Referer": "https://ram-assistant-bot.onrender.com/",
            "X-Title": "Ram Assistant Bot",
        },
    )


def answer_with_litellm(user_text, skill=None, kb_summary=""):
    """LiteLLM self-hosted proxy — base URL na ho to None. Key optional
    hai (proxy bina auth ke bhi chal sakta hai)."""
    if not has_litellm():
        return None
    system, user = build_chat_messages(user_text, skill, kb_summary)
    key = os.environ.get("LITELLM_API_KEY", "").strip()
    return _call_chat_api(
        litellm_url(),
        key,
        _model("LITELLM_MODEL", "gemini/gemini-3.6-flash"),
        system,
        user,
    )


def answer_with_pollinations(user_text, skill=None, kb_summary=""):
    """Pollinations text — bina key ke, last-resort fallback."""
    system, user = build_chat_messages(user_text, skill, kb_summary)
    return _call_pollinations(system, user)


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


def _try_keyed_brains(system, user):
    """Keyed brains, order me — pehla working jawab jeetta hai.
    Order: Gemini -> Groq -> OpenRouter -> LiteLLM (sirf set ho to) ->
    DeepSeek -> OpenAI -> Anthropic."""
    text = _call_gemini_raw(system + "\n\n" + user)
    if text:
        return text
    if has_groq_key():
        text = _call_chat_api(
            GROQ_API_URL,
            os.environ.get("GROQ_API_KEY", "").strip(),
            _model("GROQ_MODEL", "openai/gpt-oss-120b"),
            system,
            user,
        )
        if text:
            return text
    if has_openrouter_key():
        text = _call_chat_api(
            OPENROUTER_API_URL,
            os.environ.get("OPENROUTER_API_KEY", "").strip(),
            _model("OPENROUTER_MODEL", "openrouter/free"),
            system,
            user,
            extra_headers={
                "HTTP-Referer": "https://ram-assistant-bot.onrender.com/",
                "X-Title": "Ram Assistant Bot",
            },
        )
        if text:
            return text
    if has_litellm():
        text = _call_chat_api(
            litellm_url(),
            os.environ.get("LITELLM_API_KEY", "").strip(),
            _model("LITELLM_MODEL", "gemini/gemini-3.6-flash"),
            system,
            user,
        )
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


def answer(user_text, skill=None, kb_summary=""):
    """Multi-brain: Gemini -> Groq -> OpenRouter -> LiteLLM (sirf set ho
    to) -> Pollinations -> DeepSeek -> OpenAI -> Anthropic. Pehla working
    brain jeetta hai; sab fail hon to None. (Hugging Face ko brain ke
    roop me wire NAHI kiya — uska free inference credit Oct/Nov 2026
    se band hai. Puter browser-only hai, server se wire nahi ho sakta.)"""
    system, user = build_chat_messages(user_text, skill, kb_summary)
    text = _try_keyed_brains(system, user)
    if text:
        return text
    return _call_pollinations(system, user)


def answer_raw(prompt, system=None):
    """Custom prompt (jaise /code, /video, /pdf, /app ke liye) —
    keyed brains order me, phir Pollinations fallback.
    system na do to default assistant system use hota hai.
    NOTE: /code aur /video jaise lambe kaam ke liye bot.py pehle
    has_any_brain() check karta hai — Pollinations (1500-token cap)
    wahan kaafi nahi, isliye answer_raw yahan sirf fallback hai."""
    system = system or (
        "Tum Ram Mahadev ke personal assistant ho. "
        "Hinglish me jawab do, seedha aur kaam ka."
    )
    text = _try_keyed_brains(system, prompt)
    if text:
        return text
    return _call_pollinations(system, prompt)
