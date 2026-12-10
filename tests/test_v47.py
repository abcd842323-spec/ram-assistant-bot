"""bot v4.7 ke tests — "all-skills" release (10 Dec 2026, Ram ki haan):
v4.6 fix + baaki saari verified skills (reels #78, #79, #85, #90, #91
+ security-testing #65, #76, #84, #87, hard guardrail ke saath)
+ LiteLLM optional proxy brain wiring.

Saare HTTP calls mocked hain — koi real key ya network nahi chahiye.
"""
import json
import urllib.error

import pytest

import brain as brain_mod
import skillkit


BRAIN_KEYS = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY",
              "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY",
              "LITELLM_BASE_URL", "LITELLM_API_KEY", "LITELLM_MODEL"]


@pytest.fixture(autouse=True)
def clear_brain_keys(monkeypatch):
    for key in BRAIN_KEYS:
        monkeypatch.delenv(key, raising=False)


NEW_SKILLS = [
    "ponytail",
    "graphify",
    "agent-skills",
    "xtool",
    "claude-video-sfx",
    "install-any-github-skill",
    "muse-video-editing-setup",
    "claude-red-security-testing",
    "ai-bug-bounty-workflow",
    "devtools-security-testing",
    "airgorah-wifi-auditing",
]

SECURITY_SKILLS = [
    "claude-red-security-testing",
    "ai-bug-bounty-workflow",
    "devtools-security-testing",
    "airgorah-wifi-auditing",
]


def _load():
    return skillkit.load_skills()


def _by_name(skills, name):
    for sk in skills:
        if sk["name"] == name:
            return sk
    return None


# --- 1. Nayi skills load hoti hain, total 56 ---


def test_v47_new_skills_present():
    skills = _load()
    names = [s["name"] for s in skills]
    for name in NEW_SKILLS:
        assert name in names, "missing skill: " + name


def test_v47_total_skills_56():
    skills = _load()
    assert len(skills) == 56


def test_v47_omniroute_not_duplicated():
    # #78 ka OmniRoute pehle se sikhaya hua hai (v4.3) — ek hi file honi chahiye.
    skills = _load()
    names = [s["name"] for s in skills]
    assert names.count("omniroute-model-routing") == 1


# --- 2. Har nayi skill naam se match hoti hai ---


@pytest.mark.parametrize("query,expected", [
    ("ponytail kya hai", "ponytail"),
    ("graphify kya hai", "graphify"),
    ("agent skills kya hai", "agent-skills"),
    ("xtool kya hai", "xtool"),
    ("claude video sfx kya hai", "claude-video-sfx"),
    ("install any github skill", "install-any-github-skill"),
    ("muse video editing setup", "muse-video-editing-setup"),
    ("claude red security testing", "claude-red-security-testing"),
    ("ai bug bounty workflow", "ai-bug-bounty-workflow"),
    ("devtools security testing", "devtools-security-testing"),
    ("airgorah wifi auditing", "airgorah-wifi-auditing"),
])
def test_v47_match_new_skills(query, expected):
    skills = _load()
    found = skillkit.match_skill(query, skills)
    assert found is not None
    assert found["name"] == expected


# --- 3. Security skills: hard guardrail likha hai ---


@pytest.mark.parametrize("name", SECURITY_SKILLS)
def test_v47_security_guardrail(name):
    skills = _load()
    sk = _by_name(skills, name)
    assert sk is not None
    assert "HARD RULE" in sk.get("description", "")
    instructions = sk.get("instructions", "")
    assert "ILLEGAL" in instructions
    assert "permission" in instructions.lower()
    # Guardrail instructions me bhi ho (brain prompt me jata hai).
    assert "HARD RULE" in instructions


def test_v47_security_skills_refuse_others_systems():
    # Kisi aur ki site/network par mana karne ki baat instructions me ho.
    skills = _load()
    for name in SECURITY_SKILLS:
        sk = _by_name(skills, name)
        text = (sk.get("instructions", "")).lower()
        assert "mana karo" in text or "refuse" in text


# --- 4. KB summary count 56 ---


def test_v47_kb_summary_56_skills():
    import bot
    assert "56 skills" in bot.KB_SUMMARY


# --- 5. LiteLLM optional proxy brain ---


class FakeResp:
    def __init__(self, payload):
        self._data = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, n=-1):
        return self._data


def _fake_urlopen_litellm(calls, fail_hosts=()):
    def fake_urlopen(req, timeout=None):
        url = req.full_url if hasattr(req, "full_url") else str(req)
        calls.append(url)
        for host in fail_hosts:
            if host in url:
                raise urllib.error.URLError("mock network fail: " + host)
        if "my-litellm" in url:
            return FakeResp({"choices": [{"message": {"content": "litellm jawab"}}]})
        if "pollinations" in url:
            return FakeResp({"choices": [{"message": {"content": "pollinations jawab"}}]})
        raise AssertionError("unexpected URL: " + url)
    return fake_urlopen


def test_v47_litellm_off_without_env(monkeypatch):
    assert brain_mod.has_litellm() is False
    assert brain_mod.answer_with_litellm("hello") is None
    assert "LiteLLM" not in [n for n, _m in brain_mod.active_brains()]


def test_v47_litellm_on_with_env(monkeypatch):
    monkeypatch.setenv("LITELLM_BASE_URL", "http://my-litellm:4000")
    assert brain_mod.has_litellm() is True
    assert brain_mod.litellm_url() == "http://my-litellm:4000/chat/completions"
    names = [n for n, _m in brain_mod.active_brains()]
    assert "LiteLLM" in names
    rows = brain_mod.brain_status_list()
    litellm_rows = [r for r in rows if r[0] == "LiteLLM"]
    assert len(litellm_rows) == 1
    assert litellm_rows[0][2] is True  # active


def test_v47_litellm_trailing_slash_url(monkeypatch):
    monkeypatch.setenv("LITELLM_BASE_URL", "http://my-litellm:4000/")
    assert brain_mod.litellm_url() == "http://my-litellm:4000/chat/completions"


def test_v47_litellm_answer_mocked(monkeypatch):
    monkeypatch.setenv("LITELLM_BASE_URL", "http://my-litellm:4000")
    calls = []
    monkeypatch.setattr(
        brain_mod.urllib.request, "urlopen",
        _fake_urlopen_litellm(calls),
    )
    assert brain_mod.answer_with_litellm("hello") == "litellm jawab"
    assert any("my-litellm" in u for u in calls)


def test_v47_litellm_tried_after_openrouter_before_pollinations(monkeypatch):
    # Groq + OpenRouter keys set hain par fail hote hain; LiteLLM jeetta hai.
    monkeypatch.setenv("GROQ_API_KEY", "dummy-groq")
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy-or")
    monkeypatch.setenv("LITELLM_BASE_URL", "http://my-litellm:4000")
    calls = []
    monkeypatch.setattr(
        brain_mod.urllib.request, "urlopen",
        _fake_urlopen_litellm(calls, fail_hosts=("groq", "openrouter")),
    )
    assert brain_mod.answer("hello") == "litellm jawab"
    assert any("my-litellm" in u for u in calls)
    # Pollinations tak pahunchna hi nahi chahiye — LiteLLM jeet gaya.
    assert not any("pollinations" in u for u in calls)


def test_v47_no_litellm_falls_through_to_pollinations(monkeypatch):
    calls = []
    monkeypatch.setattr(
        brain_mod.urllib.request, "urlopen",
        _fake_urlopen_litellm(calls),
    )
    assert brain_mod.answer("hello") == "pollinations jawab"
