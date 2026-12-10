"""brain.py ke tests — multi-brain (Gemini/DeepSeek/OpenAI/Anthropic).

Saare HTTP calls mocked hain — koi real key ya network nahi chahiye.
"""
import json
import urllib.error

import pytest

import brain as brain_mod

BRAIN_KEYS = ["GEMINI_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]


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


def test_no_brains_without_keys():
    assert brain_mod.active_brains() == []
    assert brain_mod.has_any_brain() is False
    assert brain_mod.answer("hello") is None


def test_active_brains_order(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a")
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "d")
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    names = [n for n, _ in brain_mod.active_brains()]
    assert names == ["Gemini", "DeepSeek", "OpenAI", "Anthropic"]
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
    monkeypatch.setenv("DEEPSEEK_API_KEY", "d")
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(
            calls,
            fail_hosts=("generativelanguage", "deepseek", "openai"),
        ),
    )
    assert brain_mod.answer("hello") == "anthropic jawab"
    assert len(calls) == 4


def test_answer_none_when_all_fail(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("OPENAI_API_KEY", "o")
    calls = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        make_urlopen(calls, fail_hosts=("generativelanguage", "openai")),
    )
    assert brain_mod.answer("hello") is None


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
