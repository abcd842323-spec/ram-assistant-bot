"""v2 features ke tests — /photo, /code, /video, /github, /render,
mobile web chat /chat. Network aur brains mocked hain; live
Pollinations test network fail par skip hota hai (fail nahi)."""
import asyncio
import io
import json
import os
import urllib.error

import pytest

import bot
import brain as brain_mod
import integrations
import render_app
import tools

BRAIN_KEYS = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY",
              "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]


@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    for key in BRAIN_KEYS + ["GITHUB_PAT", "RENDER_API_KEY", "CHAT_PIN"]:
        monkeypatch.delenv(key, raising=False)


# --- fake Telegram objects ---


class FakeUser:
    id = 5802852969


class FakeMessage:
    def __init__(self, text=""):
        self.text = text
        self.replies = []
        self.photos = []
        self.documents = []

    async def reply_text(self, text, **kwargs):
        self.replies.append(text)

    async def reply_photo(self, photo, caption=None, **kwargs):
        data = photo.read() if hasattr(photo, "read") else photo
        self.photos.append((data, caption))

    async def reply_document(self, document, filename=None, caption=None, **kwargs):
        data = document.read() if hasattr(document, "read") else document
        self.documents.append((filename, data, caption))


class FakeUpdate:
    def __init__(self, text=""):
        self.message = FakeMessage(text)
        self.effective_user = FakeUser()


class FakeContext:
    def __init__(self, args=None):
        self.args = args or []
        self.user_data = {}


def run(coro):
    return asyncio.run(coro)


# --- /photo ---


class FakeImgResp:
    def __init__(self, data=b"\x89PNG fake", content_type="image/png"):
        self._data = data
        self.headers = {"Content-Type": content_type}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, n=-1):
        return self._data if n < 0 else self._data[:n]


def test_fetch_pollinations_image_ok(monkeypatch):
    def fake_urlopen(req, timeout=None):
        assert "image.pollinations.ai/prompt/" in req.full_url
        assert "cute%20panda" in req.full_url
        return FakeImgResp()

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    data, ctype = tools.fetch_pollinations_image("cute panda")
    assert data == b"\x89PNG fake"
    assert ctype == "image/png"


def test_fetch_pollinations_image_not_image(monkeypatch):
    def fake_urlopen(req, timeout=None):
        return FakeImgResp(data=b"not an image", content_type="text/html")

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    assert tools.fetch_pollinations_image("hello") is None


def test_fetch_pollinations_image_empty_prompt():
    with pytest.raises(ValueError):
        tools.fetch_pollinations_image("   ")


@pytest.mark.live
def test_live_pollinations():
    try:
        result = tools.fetch_pollinations_image("a red apple on a table")
    except Exception as e:
        pytest.skip(f"network fail: {e}")
    if result is None:
        pytest.skip("Pollinations ne image nahi di")
    data, ctype = result
    assert ctype.startswith("image/")
    assert len(data) > 1000


def test_photo_handler_sends_photo(monkeypatch):
    monkeypatch.setattr(
        "tools.fetch_pollinations_image",
        lambda prompt: (b"\x89PNG fake", "image/png"),
    )
    upd = FakeUpdate("/photo cute panda")
    run(bot.photo(upd, FakeContext(args=["cute", "panda"])))
    assert len(upd.message.photos) == 1
    data, caption = upd.message.photos[0]
    assert data == b"\x89PNG fake"
    assert "cute panda" in caption


def test_photo_handler_no_prompt(monkeypatch):
    upd = FakeUpdate("/photo")
    run(bot.photo(upd, FakeContext(args=[])))
    assert len(upd.message.photos) == 0
    assert "/photo <prompt>" in upd.message.replies[0]


def test_photo_handler_fetch_fails(monkeypatch):
    def boom(prompt):
        raise urllib.error.URLError("down")

    monkeypatch.setattr("tools.fetch_pollinations_image", boom)
    upd = FakeUpdate("/photo cat")
    run(bot.photo(upd, FakeContext(args=["cat"])))
    assert len(upd.message.photos) == 0
    assert "nahi ban payi" in upd.message.replies[0]


# --- /code ---


CODE_ANSWER = """```python
def emi(p, r, n):
    return p * r * (1 + r) ** n / ((1 + r) ** n - 1)
```
Ye EMI calculate karta hai.
File upar hai, download karke chalao."""


def test_code_handler_sends_file(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    monkeypatch.setattr(
        "brain.answer_raw", lambda prompt, system=None: CODE_ANSWER
    )
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/code python EMI calculator banao")
    run(bot.code_cmd(upd, FakeContext(args=["python", "EMI", "calculator", "banao"])))
    assert len(upd.message.documents) == 1
    filename, data, caption = upd.message.documents[0]
    assert filename.endswith(".py")
    assert b"def emi" in data
    assert "EMI calculate karta hai" in caption
    assert os.path.isfile(os.path.join(str(tmp_path), filename))


def test_code_handler_no_brain(monkeypatch):
    upd = FakeUpdate("/code python x")
    run(bot.code_cmd(upd, FakeContext(args=["python", "x"])))
    assert len(upd.message.documents) == 0
    assert "brain chahiye" in upd.message.replies[0]


def test_code_handler_caps_lines(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    long_code = "```python\n" + "\n".join(f"x{i} = {i}" for i in range(400)) + "\n```\nShort."
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: long_code)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/code python long")
    run(bot.code_cmd(upd, FakeContext(args=["python", "long"])))
    _, data, caption = upd.message.documents[0]
    assert data.decode().count("\n") <= 301
    assert "300 lines" in caption


def test_extract_fenced_code():
    code, rest = bot._extract_fenced_code("hello\n```python\nx = 1\n```\ndone")
    assert code == "x = 1"
    assert "done" in rest
    code, _ = bot._extract_fenced_code("koi code nahi")
    assert code is None


# --- /video ---


VIDEO_ANSWER = """```python
from manim import *

class GravityScene(Scene):
    def construct(self):
        self.play(Write(Text("Gravity")))
```
VOICEOVER:
What if gravity stopped for five seconds? Everything would float away.
SHOTS:
1. 0-5s — Earth spinning, voiceover hook
2. 5-15s — Objects floating up
"""


def test_video_handler_sends_three_files(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: VIDEO_ANSWER)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    started = []
    monkeypatch.setattr(bot, "_start_video_gen_thread", lambda u, t: started.append(t))
    upd = FakeUpdate("/video gravity")
    run(bot.video_cmd(upd, FakeContext(args=["gravity"])))
    assert len(upd.message.documents) == 3
    names = [d[0] for d in upd.message.documents]
    assert any(n.endswith("_manim.py") for n in names)
    assert any(n.endswith("_voiceover.txt") for n in names)
    assert any(n.endswith("_shots.txt") for n in names)
    assert len(upd.message.replies) == 1
    reply = upd.message.replies[0]
    assert "manim render" in reply
    assert "GravityScene" in reply
    assert "RENDER nahi hai" in reply
    assert "EXPERIMENTAL free video" in reply
    assert started == ["gravity"]


def test_video_handler_no_brain(monkeypatch):
    # Brain OFF ho to prep nahi banti — seedha free video try hota hai.
    started = []
    monkeypatch.setattr(bot, "_start_video_gen_thread", lambda u, t: started.append(t))
    upd = FakeUpdate("/video gravity")
    run(bot.video_cmd(upd, FakeContext(args=["gravity"])))
    assert len(upd.message.documents) == 0
    assert "free video try" in upd.message.replies[0]
    assert started == ["gravity"]


def test_video_handler_unparsed_answer(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: "plain text, no code")
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    started = []
    monkeypatch.setattr(bot, "_start_video_gen_thread", lambda u, t: started.append(t))
    upd = FakeUpdate("/video gravity")
    run(bot.video_cmd(upd, FakeContext(args=["gravity"])))
    assert len(upd.message.documents) == 1
    assert upd.message.documents[0][0].endswith(".md")
    assert started == ["gravity"]


def test_extract_video_sections():
    code, vo, shots = bot._extract_video_sections(VIDEO_ANSWER)
    assert "class GravityScene" in code
    assert "gravity stopped" in vo
    assert "Objects floating" in shots
    assert bot._extract_video_sections("no code here") == (None, None, None)


# --- /brain ---


def test_brain_cmd_shows_status(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    upd = FakeUpdate("/brain")
    run(bot.brain_cmd(upd, FakeContext()))
    text = upd.message.replies[0]
    assert "Gemini" in text
    assert "✅ ON" in text
    assert "DeepSeek" in text
    assert "OFF" in text
    assert "PAID" in text


def test_brain_status_text_none_on(monkeypatch):
    # v3: koi keyed brain ON na ho to bhi Pollinations (bina key ka
    # free fallback) ON rehta hai — isliye "keyed brain" wording hai.
    text = bot.brain_status_text()
    assert "Koi keyed brain ON nahi hai" in text
    assert "Pollinations" in text
    assert "✅ ON" in text


# --- /github + /render ---


def test_github_no_pat_public_fallback(monkeypatch):
    # PAT na ho to public API se public repos — bina key ke.
    def fake_get(url, token=None, timeout=15):
        assert token in (None, "")  # no PAT: commits call passes ""
        if url.endswith("/users/abcd842323-spec/repos?per_page=20&sort=updated&type=public"):
            return [{"name": "ram-assistant-bot", "owner": {"login": "abcd842323-spec"}}]
        if "commits" in url:
            return [{"commit": {"message": "v2 upgrade"}}]
        raise AssertionError(url)

    monkeypatch.setattr(integrations, "_get_json", fake_get)
    text = integrations.github_repos_text()
    assert "ram-assistant-bot" in text
    assert "v2 upgrade" in text
    assert "Public repos only" in text


def test_github_with_pat_mocked(monkeypatch):
    monkeypatch.setenv("GITHUB_PAT", "dummy-pat")

    def fake_get(url, token, timeout=15):
        if url.endswith("/user/repos?per_page=20&sort=updated&type=owner"):
            return [
                {"name": "ram-assistant-bot", "owner": {"login": "abcd842323-spec"}},
                {"name": "ppf-calculator", "owner": {"login": "abcd842323-spec"}},
            ]
        if "commits" in url:
            return [{"commit": {"message": "initial commit\n\nmore"}}]
        raise AssertionError(url)

    monkeypatch.setattr(integrations, "_get_json", fake_get)
    text = integrations.github_repos_text()
    assert "ram-assistant-bot" in text
    assert "initial commit" in text
    assert "ppf-calculator" in text


def test_render_no_key(monkeypatch):
    text = integrations.render_services_text()
    assert "RENDER_API_KEY" in text
    assert "dashboard.render.com" in text


def test_render_with_key_mocked(monkeypatch):
    monkeypatch.setenv("RENDER_API_KEY", "dummy-key")

    def fake_get(url, token, timeout=15):
        if url.endswith("/services?limit=20"):
            return [{"service": {"id": "srv-1", "name": "ram-assistant-bot", "type": "web"}}]
        if "deploys" in url:
            return [{"deploy": {"status": "live", "commit": {"id": "2cef24fabc"}}}]
        raise AssertionError(url)

    monkeypatch.setattr(integrations, "_get_json", fake_get)
    text = integrations.render_services_text()
    assert "ram-assistant-bot" in text
    assert "live" in text
    assert "2cef24f" in text


def test_github_handler_usage(monkeypatch):
    upd = FakeUpdate("/github")
    run(bot.github_cmd(upd, FakeContext(args=[])))
    assert "/github repos" in upd.message.replies[0]


def test_render_handler_usage(monkeypatch):
    upd = FakeUpdate("/render")
    run(bot.render_cmd(upd, FakeContext(args=[])))
    assert "/render status" in upd.message.replies[0]


# --- mobile web chat /chat ---


@pytest.fixture
def chat_client():
    render_app._CHAT_RATE.clear()
    return render_app.app.test_client()


def test_chat_page_no_pin_shows_setup(chat_client):
    resp = chat_client.get("/chat")
    assert resp.status_code == 200
    assert b"CHAT_PIN" in resp.data
    assert b"setup" in resp.data.lower() or b"band hai" in resp.data


def test_chat_page_with_pin(monkeypatch, chat_client):
    monkeypatch.setenv("CHAT_PIN", "1234")
    resp = chat_client.get("/chat")
    assert resp.status_code == 200
    assert b"Mobile Chat" in resp.data
    assert b"PIN" in resp.data


def test_chat_api_wrong_pin(monkeypatch, chat_client):
    monkeypatch.setenv("CHAT_PIN", "1234")
    resp = chat_client.post("/api/chat", json={"pin": "9999", "message": "hi"})
    assert resp.status_code == 403
    assert resp.get_json()["ok"] is False


def test_chat_api_no_pin_set(chat_client):
    resp = chat_client.post("/api/chat", json={"pin": "1234", "message": "hi"})
    assert resp.status_code == 403


def test_chat_api_right_pin_answers(monkeypatch, chat_client):
    monkeypatch.setenv("CHAT_PIN", "1234")
    monkeypatch.setattr(
        brain_mod, "answer", lambda msg, skill=None, kb_summary="": "jawab: " + msg
    )
    resp = chat_client.post("/api/chat", json={"pin": "1234", "message": "hello bot"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ok"] is True
    assert "hello bot" in data["answer"]


def test_chat_api_brain_off(monkeypatch, chat_client):
    monkeypatch.setenv("CHAT_PIN", "1234")
    monkeypatch.setattr(brain_mod, "answer", lambda *a, **k: None)
    resp = chat_client.post("/api/chat", json={"pin": "1234", "message": "hi"})
    assert resp.status_code == 503
    assert resp.get_json()["ok"] is False


def test_chat_api_rate_limit(monkeypatch, chat_client):
    monkeypatch.setenv("CHAT_PIN", "1234")
    monkeypatch.setattr(brain_mod, "answer", lambda *a, **k: "ok")
    statuses = []
    for _ in range(31):
        resp = chat_client.post("/api/chat", json={"pin": "1234", "message": "hi"})
        statuses.append(resp.status_code)
    assert statuses.count(200) == 30
    assert statuses[-1] == 429


def test_chat_api_empty_message(monkeypatch, chat_client):
    monkeypatch.setenv("CHAT_PIN", "1234")
    resp = chat_client.post("/api/chat", json={"pin": "1234", "message": "   "})
    assert resp.status_code == 400
