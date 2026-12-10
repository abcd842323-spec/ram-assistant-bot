"""brain.py ke tests — multi-brain (Gemini/DeepSeek/OpenAI/Anthropic).

Saare HTTP calls mocked hain — koi real key ya network nahi chahiye.
"""
import json
import urllib.error

import pytest

import brain as brain_mod

BRAIN_KEYS = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY",
              "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]


@pytest.fixture(autouse=True)
def clear_brain_keys(monkeypatch):
    for key in BRAIN_KEYS:
        monkeypatch.delenv(key, raising=False)


class FakeResp:
    def __init__(self, payload):
        self._data = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, n=-1):
        return self._data


def make_urlopen(calls, fail_hosts=(), payloads=None):
    """Fake urlopen: har call ka URL record karo; fail_hosts wale
    host par URLError raise karo; baaki par payloads[host] ya default
    success JSON wapas karo."""
    payloads = payloads or {}

    def fake_urlopen(req, timeout=None):
        url = req.full_url if hasattr(req, "full_url") else str(req)
        calls.append(url)
        for host in fail_hosts:
            if host in url:
                raise urllib.error.URLError("mock network fail: " + host)
        if "generativelanguage" in url:
            return FakeResp(payloads.get("gemini", {
                "candidates": [{"content": {"parts": [{"text": "gemini jawab"}]}}]
            }))
        if "deepseek" in url:
            return FakeResp(payloads.get("deepseek", {
                "choices": [{"message": {"content": "deepseek jawab"}}]
            }))
        # NOTE: Groq ka URL ".../openai/v1/..." hota hai — isliye "groq"
        # check "openai" check se PEHLE aana chahiye.
        if "groq" in url:
            return FakeResp(payloads.get("groq", {
                "choices": [{"message": {"content": "groq jawab"}}]
            }))
        if "openrouter" in url:
            return FakeResp(payloads.get("openrouter", {
                "choices": [{"message": {"content": "openrouter jawab"}}]
            }))
        if "pollinations" in url:
            return FakeResp(payloads.get("pollinations", {
                "choices": [{"message": {"content": "pollinations jawab"}}]
            }))
        if "openai" in url:
            return FakeResp(payloads.get("openai", {
                "choices": [{"message": {"content": "openai jawab"}}]
            }))
        if "anthropic" in url:
            return FakeResp(payloads.get("anthropic", {
                "content": [{"type": "text", "text": "anthropic jawab"}]
            }))
        raise AssertionError("unexpected URL: " + url)

    return fake_urlopen


# --- key checks + active brains ---


def test_no_brains_without_keys(monkeypatch):
    # Pollinations bina key ka live fallback hai — use mock karo taaki
    # test deterministic rahe (network par depend na kare).
    monkeypatch.setattr(brain_mod, "_call_pollinations", lambda *a, **k: None)
    assert brain_mod.active_brains() == []
    assert brain_mod.has_any_brain() is False
    assert brain_mod.answer("hello") is None
    # Pollinations key ke bina bhi fallback ke roop me ON rehta hai.
    assert brain_mod.has_pollinations() is True
    rows = dict((n, active) for n, _m, active, _note in brain_mod.brain_status_list())
    assert rows["Pollinations"] is True


def test_active_brains_order(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a")
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "d")
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "gr")
    monkeypatch.setenv("OPENROUTER_API_KEY", "or")
    names = [n for n, _ in brain_mod.active_brains()]
    assert names == ["Gemini", "Groq", "OpenRouter", "DeepSeek", "OpenAI", "Anthropic"]
    assert brain_mod.has_any_brain() is True


def test_active_brains_partial(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    names = [n for n, _ in brain_mod.active_brains()]
    assert names == ["OpenAI"]
    assert brain_mod.has_openai_key() is True
    assert brain_mod.has_deepseek_key() is False
    assert brain_mod.has_anthropic_key() is False


# --- answer() order + fallback ---


def test_answer_uses_gemini_first(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "d")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen", make_urlopen(calls)
    )
    assert brain_mod.answer("hello") == "gemini jawab"
    assert len(calls) == 1
    assert "generativelanguage" in calls[0]


def test_answer_falls_back_to_deepseek(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "d")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(calls, fail_hosts=("generativelanguage",)),
    )
    assert brain_mod.answer("hello") == "deepseek jawab"
    assert len(calls) == 2
    assert "generativelanguage" in calls[0]
    assert "deepseek" in calls[1]


def test_answer_falls_through_all_brains(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "gr")
    monkeypatch.setenv("OPENROUTER_API_KEY", "or")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "d")
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(
            calls,
            fail_hosts=("generativelanguage", "groq", "openrouter", "deepseek", "openai"),
        ),
    )
    assert brain_mod.answer("hello") == "anthropic jawab"
    assert len(calls) == 6


def test_answer_falls_back_to_groq(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "gr")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(calls, fail_hosts=("generativelanguage",)),
    )
    assert brain_mod.answer("hello") == "groq jawab"
    assert len(calls) == 2
    assert "groq" in calls[1]


def test_answer_falls_back_to_openrouter(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("OPENROUTER_API_KEY", "or")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(calls, fail_hosts=("generativelanguage",)),
    )
    assert brain_mod.answer("hello") == "openrouter jawab"
    assert len(calls) == 2
    assert "openrouter" in calls[1]


def test_answer_falls_back_to_pollinations_no_keys(monkeypatch):
    """Koi key na ho to bhi Pollinations (bina key ke) jawab deta hai."""
    calls = []
    monkeypatch.setattr("urllib.request.urlopen", make_urlopen(calls))
    assert brain_mod.answer("hello") == "pollinations jawab"
    assert len(calls) == 1
    assert "pollinations" in calls[0]


def test_answer_none_when_all_fail(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(calls, fail_hosts=("generativelanguage", "openai", "pollinations")),
    )
    assert brain_mod.answer("hello") is None
    assert len(calls) == 3


# --- per-brain functions ---


def test_answer_with_gemini_uses_build_prompt(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    calls = []
    seen_bodies = []

    orig = make_urlopen(calls)

    def spy(req, timeout=None):
        seen_bodies.append(req.data.decode("utf-8"))
        return orig(req, timeout)

    monkeypatch.setattr("urllib.request.urlopen", spy)
    assert brain_mod.answer_with_gemini("mera sawal") == "gemini jawab"
    assert "mera sawal" in seen_bodies[0]
    assert "Ram Mahadev" in seen_bodies[0]


def test_answer_with_deepseek_no_key():
    assert brain_mod.answer_with_deepseek("hello") is None


def test_answer_with_openai(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    calls = []
    monkeypatch.setattr("urllib.request.urlopen", make_urlopen(calls))
    assert brain_mod.answer_with_openai("hello") == "openai jawab"
    assert "openai" in calls[0]


def test_answer_with_anthropic(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a")
    calls = []
    monkeypatch.setattr("urllib.request.urlopen", make_urlopen(calls))
    assert brain_mod.answer_with_anthropic("hello") == "anthropic jawab"
    assert "anthropic" in calls[0]


def test_answer_raw_custom_prompt(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    calls = []
    seen_bodies = []
    orig = make_urlopen(calls)

    def spy(req, timeout=None):
        seen_bodies.append(req.data.decode("utf-8"))
        return orig(req, timeout)

    monkeypatch.setattr("urllib.request.urlopen", spy)
    out = brain_mod.answer_raw("Write code for X", system="You are a coder.")
    assert out == "gemini jawab"
    assert "Write code for X" in seen_bodies[0]
    assert "You are a coder." in seen_bodies[0]


def test_build_chat_messages():
    system, user = brain_mod.build_chat_messages(
        "mera sawal", skill={"name": "test-skill", "instructions": "karo ye"},
        kb_summary="status: ok",
    )
    assert "Ram Mahadev" in system
    assert "mera sawal" in user
    assert "test-skill" in user
    assert "status: ok" in user


# --- v3: Groq / OpenRouter / Pollinations ---


def test_answer_with_groq_no_key():
    assert brain_mod.answer_with_groq("hello") is None
    assert brain_mod.has_groq_key() is False


def test_answer_with_groq(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gr")
    calls = []
    monkeypatch.setattr("urllib.request.urlopen", make_urlopen(calls))
    assert brain_mod.answer_with_groq("hello") == "groq jawab"
    assert "groq" in calls[0]
    assert brain_mod.has_groq_key() is True


def test_answer_with_openrouter_no_key():
    assert brain_mod.answer_with_openrouter("hello") is None
    assert brain_mod.has_openrouter_key() is False


def test_answer_with_openrouter(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "or")
    calls = []
    monkeypatch.setattr("urllib.request.urlopen", make_urlopen(calls))
    assert brain_mod.answer_with_openrouter("hello") == "openrouter jawab"
    assert "openrouter" in calls[0]
    assert brain_mod.has_openrouter_key() is True


def test_answer_with_pollinations_no_key_needed(monkeypatch):
    """Pollinations ko koi key nahi chahiye — hamesha available."""
    calls = []
    monkeypatch.setattr("urllib.request.urlopen", make_urlopen(calls))
    assert brain_mod.answer_with_pollinations("hello") == "pollinations jawab"
    assert "pollinations" in calls[0]
    assert brain_mod.has_pollinations() is True


def test_brain_status_list(monkeypatch):
    rows = brain_mod.brain_status_list()
    names = [r[0] for r in rows]
    assert names == ["Gemini", "Groq", "OpenRouter", "LiteLLM", "Pollinations",
                     "DeepSeek", "OpenAI", "Anthropic"]
    poll = [r for r in rows if r[0] == "Pollinations"][0]
    assert poll[2] is True  # bina key ke bhi active
    groq = [r for r in rows if r[0] == "Groq"][0]
    assert groq[2] is False  # key nahi lagi
    litellm = [r for r in rows if r[0] == "LiteLLM"][0]
    assert litellm[2] is False  # base URL nahi lagi
    monkeypatch.setenv("GROQ_API_KEY", "gr")
    groq = [r for r in brain_mod.brain_status_list() if r[0] == "Groq"][0]
    assert groq[2] is True


def test_answer_raw_falls_back_to_pollinations(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(calls, fail_hosts=("generativelanguage",)),
    )
    out = brain_mod.answer_raw("Write code for X")
    assert out == "pollinations jawab"
    assert len(calls) == 2
