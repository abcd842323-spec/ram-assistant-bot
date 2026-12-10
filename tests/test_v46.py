"""bot v4.6 ke tests — Ram ki shikayat (10 Dec 2026):
"bot bas faltu kam kar raha hai — use Muse jaisa banao".

Cover karta hai:
  1. Intent routing — mausam/time/wiki/calc/kholo free text seedha
     built-in tools se jawab de, brain ko call kiye bina.
  2. Honest fallback — note-save jawab me kabhi "Muse check karke"
     wala vaada nahi.
  3. Link + brain fail — page padh liya par brain fail ho to seedha
     batao, KB/note fallback me mat giro.
  4. Brain prompt deflection removal — "Muse ko note kar diya" ab
     prompt me nahi hai.
  5. KB refresh — 10 Dec shaam ke facts (league complete, TeePublic
     console screenshot, Video 9 LIVE, mxo blog posts).

Saare HTTP calls mocked hain — koi real key ya network nahi chahiye.
"""
import asyncio

import pytest

import bot
import brain as brain_mod
import skillkit
import tools


BRAIN_KEYS = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY",
              "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]


@pytest.fixture(autouse=True)
def clear_brain_keys(monkeypatch):
    for key in BRAIN_KEYS:
        monkeypatch.delenv(key, raising=False)


# --- fake Telegram objects (test_v3 pattern) ---


class FakeUser:
    id = 5802852969


class FakeMessage:
    def __init__(self, text=""):
        self.text = text
        self.replies = []

    async def reply_text(self, text, **kwargs):
        self.replies.append(text)


class FakeUpdate:
    def __init__(self, text=""):
        self.message = FakeMessage(text)
        self.effective_user = FakeUser()
        self.effective_chat = None


class FakeContext:
    def __init__(self, args=None):
        self.args = args or []
        self.user_data = {}


def run(coro):
    return asyncio.run(coro)


def no_skills(monkeypatch):
    monkeypatch.setattr(skillkit, "load_skills", lambda: [])


def brain_must_not_run(monkeypatch):
    """Brain call ho to test fail — routing ko brain ki zaroorat nahi."""

    def boom(*args, **kwargs):
        raise AssertionError("brain call nahi hona chahiye — intent routing jeetta hai")

    monkeypatch.setattr(brain_mod, "answer", boom)


# --- 1. Intent routing: on_text, brain mocked to None / must-not-run ---


def test_on_text_weather_routes_to_tool(monkeypatch):
    no_skills(monkeypatch)
    brain_must_not_run(monkeypatch)
    monkeypatch.setattr(
        tools, "weather_text",
        lambda city: "🌤️ Mausam — " + city + "\n🌡️ Temperature: 18°C — saaf aasmaan ☀️",
    )
    upd = FakeUpdate("aaj mausam kaisa hai")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    assert "18°C" in upd.message.replies[0]
    assert "Muse check karke" not in upd.message.replies[0]


def test_on_text_weather_with_city(monkeypatch):
    no_skills(monkeypatch)
    brain_must_not_run(monkeypatch)
    seen = {}

    def fake_weather(city):
        seen["city"] = city
        return "🌤️ Mausam — " + city

    monkeypatch.setattr(tools, "weather_text", fake_weather)
    upd = FakeUpdate("varanasi ka mausam kaisa hai")
    run(bot.on_text(upd, FakeContext()))
    assert seen["city"].lower() == "varanasi"
    assert "Varanasi" in upd.message.replies[0] or "varanasi" in upd.message.replies[0]


def test_on_text_time_routes_to_tool(monkeypatch):
    no_skills(monkeypatch)
    brain_must_not_run(monkeypatch)
    upd = FakeUpdate("kitne baje hain")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    assert "IST" in upd.message.replies[0]
    assert "🕐" in upd.message.replies[0]


def test_on_text_calc_routes_to_tool(monkeypatch):
    no_skills(monkeypatch)
    brain_must_not_run(monkeypatch)
    upd = FakeUpdate("12*8")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    assert upd.message.replies[0] == "🧮 12*8 = 96"


def test_on_text_wiki_routes_to_tool(monkeypatch):
    no_skills(monkeypatch)
    brain_must_not_run(monkeypatch)
    monkeypatch.setattr(
        tools, "wiki_text",
        lambda topic: "📚 " + topic + " — test summary",
    )
    upd = FakeUpdate("wiki Taj Mahal")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    assert "Taj Mahal" in upd.message.replies[0]


def test_on_text_kholo_routes_to_link(monkeypatch):
    no_skills(monkeypatch)
    brain_must_not_run(monkeypatch)
    upd = FakeUpdate("youtube kholo")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    assert "https://www.youtube.com/" in upd.message.replies[0]
    assert "browser me khul jayega" in upd.message.replies[0]


# --- Router unit tests: unsure ho to None (brain flow par chhod do) ---


def test_router_unsure_weather_poem_returns_none():
    # "mausam par kavita likho" mausam ka sawal nahi — brain ko jana chahiye.
    assert bot._route_builtin_intent("mausam par kavita likho") is None


def test_router_unsure_rain_question_returns_none():
    assert bot._route_builtin_intent("kal baarish hogi kya") is None


def test_router_date_like_text_returns_none():
    # "12-8" date bhi ho sakta hai — calc mat karo, brain ko jane do.
    assert bot._route_builtin_intent("12-8") is None
    assert bot._route_builtin_intent("10-12-2026") is None


def test_router_calc_direct():
    assert bot._route_builtin_intent("12*8") == "🧮 12*8 = 96"
    assert bot._route_builtin_intent("150*12") == "🧮 150*12 = 1800"


def test_on_text_unsure_falls_through_to_brain(monkeypatch):
    no_skills(monkeypatch)
    monkeypatch.setattr(
        brain_mod, "answer", lambda *a, **k: "brain jawab"
    )
    upd = FakeUpdate("kal baarish hogi kya")
    run(bot.on_text(upd, FakeContext()))
    assert upd.message.replies == ["brain jawab"]


# --- 2. Honest fallback ---


def test_on_text_unanswerable_honest_fallback(monkeypatch):
    no_skills(monkeypatch)
    monkeypatch.setattr(brain_mod, "answer", lambda *a, **k: None)
    monkeypatch.setattr(bot, "_add_note", lambda text, tag="note": 7)
    upd = FakeUpdate("bilkul ajnabi sawal xyzqq")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    reply = upd.message.replies[0]
    assert "#7" in reply
    assert "Muse check karke" not in reply
    assert "Muse ko note" not in reply
    assert "Muse se main chat" in reply


def test_note_fallback_never_promises_muse(monkeypatch):
    # Brain ON ho ya OFF — dono me vaada nahi hona chahiye.
    for env_key in ("GEMINI_API_KEY", None):
        if env_key:
            monkeypatch.setenv(env_key, "dummy-key")
        else:
            for key in BRAIN_KEYS:
                monkeypatch.delenv(key, raising=False)
        text = bot._note_fallback_text(5)
        assert "Muse check karke" not in text
        assert "Muse ko note kar diya" not in text
        assert "#5" in text
        if env_key:
            monkeypatch.delenv(env_key, raising=False)


# --- 3. Link + brain fail: seedha batao, note fallback nahi ---


def test_on_text_link_brain_fail_plain_message(monkeypatch):
    no_skills(monkeypatch)
    monkeypatch.setattr(
        tools, "fetch_url_text", lambda url, timeout=15: ("T", "page text")
    )
    monkeypatch.setattr(brain_mod, "answer_raw", lambda prompt, system=None: None)

    def no_plain_answer(*args, **kwargs):
        raise AssertionError("plain brain/KB/note flow nahi chalna chahiye")

    monkeypatch.setattr(brain_mod, "answer", no_plain_answer)
    monkeypatch.setattr(bot, "_add_note", no_plain_answer)
    upd = FakeUpdate("https://example.com/post ye kya hai?")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    reply = upd.message.replies[0]
    assert "Page padh liya, par brain se jawab nahi mil paya" in reply
    assert "note" not in reply.lower()
    assert "Muse check karke" not in reply


# --- 4. Brain prompt deflection removal ---


def test_brain_prompts_no_deflection():
    prompt = brain_mod.build_prompt("mera sawal", kb_summary="status: ok")
    assert "Muse ko note kar diya" not in prompt
    assert "mujhe ye nahi pata" in prompt
    system, user = brain_mod.build_chat_messages(
        "mera sawal", kb_summary="status: ok"
    )
    assert "Muse ko note kar diya" not in system
    assert "mujhe ye nahi pata" in system
    assert "mera sawal" in user


# --- 5. KB refresh: 10 Dec shaam ke facts ---


def test_kb_summary_league_complete():
    assert "100% COMPLETE" in bot.KB_SUMMARY
    assert "6,100" in bot.KB_SUMMARY
    assert "Sat 12 Dec 11:00" in bot.KB_SUMMARY
    assert "prerequisites baki" not in bot.KB_SUMMARY


def test_kb_summary_teepublic_console_screenshot():
    assert "14:13" in bot.KB_SUMMARY
    assert "console screenshot" in bot.KB_SUMMARY
    assert "reply pending" not in bot.KB_SUMMARY


def test_kb_summary_video9_live_and_mxo_posts():
    assert "Video 9 (Teleport 1 Inch) LIVE" in bot.KB_SUMMARY
    assert "scheduled" not in bot.KB_SUMMARY.lower()
    assert "EMI Calculator" in bot.KB_SUMMARY
    assert "56 skills" in bot.KB_SUMMARY
    assert "PWA live" in bot.KB_SUMMARY


def test_kb_answers_refreshed():
    league = bot._kb_answer("ai force league kya hai")
    assert league is not None
    assert "100% COMPLETE" in league
    assert "prerequisites baki" not in league
    teepublic = bot._kb_answer("teepublic ticket kya hai")
    assert teepublic is not None
    assert "console screenshot" in teepublic
    assert "reply baki hai" not in teepublic
    stickman = bot._kb_answer("stickman what if video 9")
    assert stickman is not None
    assert "LIVE 10 Dec" in stickman
    assert "SCHEDULED" not in stickman
    blog = bot._kb_answer("mxo blog posts")
    assert blog is not None
    assert "EMI Calculator" in blog
    assert "BMI" not in blog
