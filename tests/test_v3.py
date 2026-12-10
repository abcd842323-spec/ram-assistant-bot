"""bot v3 ke tests — link intelligence, /pdf, /app, free brains,
experimental free video (mocked Gradio), /brain display.

Saare HTTP calls mocked hain — koi real key ya network nahi chahiye.
Live tests (@pytest.mark.live) network fail hone par skip hote hain.
"""
import asyncio
import json
import urllib.error

import pytest

import bot
import brain as brain_mod
import pdfgen
import skillkit
import tools
import video_gen


BRAIN_KEYS = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY",
              "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]


@pytest.fixture(autouse=True)
def clear_brain_keys(monkeypatch):
    for key in BRAIN_KEYS:
        monkeypatch.delenv(key, raising=False)


# --- fake Telegram objects (test_v2 pattern) ---


class FakeChat:
    def __init__(self, chat_id=5802852969):
        self.id = chat_id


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

    async def reply_document(self, document, filename=None, caption=None, **kwargs):
        data = document.read() if hasattr(document, "read") else document
        self.documents.append((filename, data, caption))


class FakeUpdate:
    def __init__(self, text=""):
        self.message = FakeMessage(text)
        self.effective_user = FakeUser()
        self.effective_chat = FakeChat()


class FakeContext:
    def __init__(self, args=None):
        self.args = args or []
        self.user_data = {}


def run(coro):
    return asyncio.run(coro)


class FakeResp:
    def __init__(self, data=b"", content_type="text/html"):
        self._data = data
        self.headers = {"Content-Type": content_type}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, n=-1):
        return self._data if n < 0 else self._data[:n]

    def close(self):
        pass


# --- link intelligence: extract_urls ---


def test_extract_urls():
    assert tools.extract_urls("dekho https://example.com/page?a=1 aur http://x.in") == [
        "https://example.com/page?a=1", "http://x.in",
    ]
    assert tools.extract_urls("koi link nahi") == []
    assert tools.extract_urls("") == []


# --- link intelligence: fetch_url_text (mocked) ---

HTML_PAGE = b"""<html><head><title>Test Page Title</title>
<meta name="description" content="Ye page test ke liye hai.">
<meta property="og:description" content="OG description.">
<style>.x{color:red}</style>
<script>var secret = 1;</script>
</head><body><h1>Hello Duniya</h1><p>Ye readable text hai.</p></body></html>"""


def test_fetch_url_text_ok(monkeypatch):
    monkeypatch.setattr(
        "urllib.request.urlopen", lambda req, timeout=None: FakeResp(HTML_PAGE)
    )
    title, text = tools.fetch_url_text("https://example.com/page")
    assert title == "Test Page Title"
    assert "Hello Duniya" in text
    assert "readable text" in text
    assert "secret" not in text  # script hata diya
    assert "color:red" not in text  # style hata diya
    assert len(text) <= 8000


def test_fetch_url_text_plain_text(monkeypatch):
    monkeypatch.setattr(
        "urllib.request.urlopen",
        lambda req, timeout=None: FakeResp(b"plain text page", "text/plain"),
    )
    title, text = tools.fetch_url_text("https://example.com/robots.txt")
    assert text == "plain text page"


def test_fetch_url_text_403(monkeypatch):
    def boom(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)

    monkeypatch.setattr("urllib.request.urlopen", boom)
    with pytest.raises(ValueError) as exc:
        tools.fetch_url_text("https://facebook.com/share/xyz")
    assert "khul nahi paya" in str(exc.value)


def test_fetch_url_text_non_html(monkeypatch):
    monkeypatch.setattr(
        "urllib.request.urlopen",
        lambda req, timeout=None: FakeResp(b"\x89PNG", "image/png"),
    )
    with pytest.raises(ValueError):
        tools.fetch_url_text("https://example.com/img.png")


def test_fetch_url_text_no_readable_text(monkeypatch):
    monkeypatch.setattr(
        "urllib.request.urlopen",
        lambda req, timeout=None: FakeResp(b"<html><head></head><body></body></html>"),
    )
    with pytest.raises(ValueError):
        tools.fetch_url_text("https://example.com/empty")


def test_fetch_url_text_bad_url():
    with pytest.raises(ValueError):
        tools.fetch_url_text("ye link nahi hai")


def test_link_answer_prompt():
    prompt = tools.link_answer_prompt(
        "https://example.com", "Title", "page ka text", "ye kya hai?"
    )
    assert "https://example.com" in prompt
    assert "Title" in prompt
    assert "page ka text" in prompt
    assert "ye kya hai?" in prompt


@pytest.mark.live
def test_live_fetch_example_com():
    try:
        title, text = tools.fetch_url_text("https://example.com")
    except Exception as e:
        pytest.skip(f"network fail: {e}")
    assert title == "Example Domain"
    assert "Example Domain" in text


# --- pdfgen ---

STRUCTURED = """# EMI Guide

## Kya hai EMI?
- EMI = Equated Monthly Installment
- Har mahine fixed amount

## Formula
- EMI = P*r*(1+r)^n / ((1+r)^n - 1)
Plain paragraph line.
"""


def test_parse_structured():
    title, sections = pdfgen.parse_structured(STRUCTURED)
    assert title == "EMI Guide"
    assert len(sections) == 2
    assert sections[0][0] == "Kya hai EMI?"
    assert sections[0][1][0] == ("bullet", "EMI = Equated Monthly Installment")
    assert sections[1][1][1] == ("para", "Plain paragraph line.")


def test_parse_structured_empty():
    title, sections = pdfgen.parse_structured("")
    assert title == ""
    assert sections == []


def test_build_pdf_bytes_real_pdf():
    title, sections = pdfgen.parse_structured(STRUCTURED)
    data = pdfgen.build_pdf_bytes(title, sections)
    assert data[:5] == b"%PDF-"
    assert data.rstrip().endswith(b"%%EOF")
    assert len(data) > 500


def test_build_pdf_devanagari_no_crash():
    # Devanagari '?' ban jata hai (fpdf2 core fonts latin-1 only) —
    # crash nahi hona chahiye, valid PDF banna chahiye.
    data = pdfgen.build_pdf_bytes("Test", [("Heading", [("bullet", "नमस्ते दुनिया")])])
    assert data[:5] == b"%PDF-"


# --- /link handler ---


def test_link_handler_sends_summary(monkeypatch):
    monkeypatch.setattr(
        "tools.fetch_url_text", lambda url, timeout=15: ("Test Page", "page text")
    )
    monkeypatch.setattr(
        "brain.answer_raw", lambda prompt, system=None: "summary jawab"
    )
    upd = FakeUpdate("/link https://example.com ye kya hai?")
    run(bot.link_cmd(upd, FakeContext(args=["https://example.com", "ye", "kya", "hai?"])))
    assert len(upd.message.replies) == 1
    assert "Test Page" in upd.message.replies[0]
    assert "summary jawab" in upd.message.replies[0]


def test_link_handler_no_args():
    upd = FakeUpdate("/link")
    run(bot.link_cmd(upd, FakeContext(args=[])))
    assert "/link <url>" in upd.message.replies[0]


def test_link_handler_fetch_fails(monkeypatch):
    def boom(url, timeout=15):
        raise ValueError("link khul nahi paya (HTTP 403)")

    monkeypatch.setattr("tools.fetch_url_text", boom)
    upd = FakeUpdate("/link https://facebook.com/share/xyz")
    run(bot.link_cmd(upd, FakeContext(args=["https://facebook.com/share/xyz"])))
    assert "khul nahi paya" in upd.message.replies[0]
    assert len(upd.message.replies) == 1


def test_link_handler_brain_fails(monkeypatch):
    monkeypatch.setattr(
        "tools.fetch_url_text", lambda url, timeout=15: ("T", "text")
    )
    monkeypatch.setattr("brain.answer_raw", lambda prompt, system=None: None)
    upd = FakeUpdate("/link https://example.com")
    run(bot.link_cmd(upd, FakeContext(args=["https://example.com"])))
    assert "jawab nahi mil paya" in upd.message.replies[0]


# --- on_text link intelligence ---


def test_on_text_link_message(monkeypatch):
    monkeypatch.setattr("skillkit.load_skills", lambda: [])
    monkeypatch.setattr(
        "tools.fetch_url_text", lambda url, timeout=15: ("Blog Post", "post text")
    )
    monkeypatch.setattr(
        "brain.answer_raw", lambda prompt, system=None: "link ka jawab"
    )

    def no_plain_answer(*args, **kwargs):
        raise AssertionError("plain brain answer nahi chahiye — link path jeetta hai")

    monkeypatch.setattr("brain.answer", no_plain_answer)
    upd = FakeUpdate("https://example.com/post ye kya hai?")
    run(bot.on_text(upd, FakeContext()))
    assert len(upd.message.replies) == 1
    assert "Blog Post" in upd.message.replies[0]
    assert "link ka jawab" in upd.message.replies[0]


def test_on_text_link_fetch_fails_graceful(monkeypatch):
    monkeypatch.setattr("skillkit.load_skills", lambda: [])

    def boom(url, timeout=15):
        raise ValueError("link khul nahi paya (HTTP 403)")

    monkeypatch.setattr("tools.fetch_url_text", boom)
    upd = FakeUpdate("https://facebook.com/share/xyz")
    run(bot.on_text(upd, FakeContext()))
    assert "khul nahi paya" in upd.message.replies[0]


# --- /pdf handler ---


def test_pdf_handler_sends_pdf(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: STRUCTURED)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/pdf EMI guide")
    run(bot.pdf_cmd(upd, FakeContext(args=["EMI", "guide"])))
    assert len(upd.message.documents) == 1
    filename, data, caption = upd.message.documents[0]
    assert filename.endswith(".pdf")
    assert data[:5] == b"%PDF-"
    assert len(data) > 500
    assert "EMI Guide" in caption


def test_pdf_handler_no_brain(monkeypatch):
    upd = FakeUpdate("/pdf EMI")
    run(bot.pdf_cmd(upd, FakeContext(args=["EMI"])))
    assert len(upd.message.documents) == 0
    assert "brain chahiye" in upd.message.replies[0]


def test_pdf_handler_brain_fails(monkeypatch):
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: None)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/pdf EMI")
    run(bot.pdf_cmd(upd, FakeContext(args=["EMI"])))
    assert "nahi mil paya" in upd.message.replies[0]


def test_pdf_handler_unstructured(monkeypatch):
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: "   \n\n  ")
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/pdf EMI")
    run(bot.pdf_cmd(upd, FakeContext(args=["EMI"])))
    assert "structured content nahi diya" in upd.message.replies[0]


# --- /app handler ---

APP_ANSWER = """```html
<!DOCTYPE html>
<html><head><style>body{font-size:16px}</style></head>
<body><h1>EMI Calculator</h1><script>console.log(1)</script></body></html>
```
Ye EMI calculator app hai."""


def test_app_handler_sends_html(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: APP_ANSWER)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/app EMI calculator")
    run(bot.app_cmd(upd, FakeContext(args=["EMI", "calculator"])))
    assert len(upd.message.documents) == 1
    filename, data, caption = upd.message.documents[0]
    assert filename.endswith(".html")
    assert b"<!DOCTYPE html>" in data
    assert b"EMI Calculator" in data
    assert "browser me kholo" in caption


def test_app_handler_no_brain(monkeypatch):
    upd = FakeUpdate("/app EMI calculator")
    run(bot.app_cmd(upd, FakeContext(args=["EMI", "calculator"])))
    assert len(upd.message.documents) == 0
    assert "brain chahiye" in upd.message.replies[0]


def test_app_handler_no_html(monkeypatch):
    monkeypatch.setattr(
        "brain.answer_raw", lambda p, system=None: "plain text, no html here"
    )
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/app x")
    run(bot.app_cmd(upd, FakeContext(args=["x"])))
    assert len(upd.message.documents) == 0
    assert "HTML app nahi diya" in upd.message.replies[0]


def test_app_handler_caps_lines(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "FILES_DIR", str(tmp_path))
    long_html = "```html\n" + "\n".join(f"<p>line {i}</p>" for i in range(500)) + "\n```"
    monkeypatch.setattr("brain.answer_raw", lambda p, system=None: long_html)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    upd = FakeUpdate("/app long app")
    run(bot.app_cmd(upd, FakeContext(args=["long", "app"])))
    _, data, caption = upd.message.documents[0]
    assert data.decode().count("\n") <= 401
    assert "400 lines" in caption


# --- /brain display (v3) ---


def test_brain_status_text_lists_free_brains():
    text = bot.brain_status_text()
    for name in ("Gemini", "Groq", "OpenRouter", "Pollinations",
                 "DeepSeek", "OpenAI", "Anthropic"):
        assert name in text, name
    assert "FREE" in text


# --- video_gen (mocked Gradio protocol) ---

SSE_SUCCESS = (
    b'data: {"msg":"estimation","event_id":"e1","rank":0,"queue_size":1,"rank_eta":30}\n\n'
    b'data: {"msg":"process_starts","event_id":"e1"}\n\n'
    b'data: {"msg":"process_completed","event_id":"e1","output":'
    b'{"data":[{"url":"/gradio_api/file=/tmp/v.mp4","orig_name":"video.mp4"}],'
    b'"success":true}}\n\n'
    b'data: {"msg":"close_stream","event_id":null}\n\n'
)

SSE_QUOTA = (
    b'data: {"msg":"process_completed","event_id":"e1","output":'
    b'{"error":"You have exceeded your ZeroGPU quota (180s requested vs. 117s left). '
    b'Try again in 21:49:05. Authenticate with a Hugging Face token for more quota",'
    b'"success":false}}\n\n'
)


class FakeSSE:
    def __init__(self, chunks):
        self._chunks = list(chunks)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, n=-1):
        if not self._chunks:
            return b""
        return self._chunks.pop(0)

    def close(self):
        pass


def make_gradio_urlopen(sse_payload=SSE_SUCCESS, video_bytes=b"FAKEVIDEO" * 300,
                        join_status=200):
    seen = {"join_body": None}

    def fake_urlopen(req, timeout=None):
        url = req.full_url if hasattr(req, "full_url") else str(req)
        if "/gradio_api/queue/join" in url:
            seen["join_body"] = json.loads(req.data.decode("utf-8"))
            if join_status != 200:
                raise urllib.error.HTTPError(url, join_status, "err", {}, None)
            return FakeResp(json.dumps({"event_id": "e1"}).encode())
        if "/gradio_api/queue/data" in url:
            return FakeSSE([sse_payload])
        if "/gradio_api/file=" in url:
            return FakeResp(video_bytes, "video/mp4")
        raise AssertionError("unexpected URL: " + url)

    fake_urlopen.seen = seen
    return fake_urlopen


def test_video_gen_success(monkeypatch):
    fake = make_gradio_urlopen()
    monkeypatch.setattr("urllib.request.urlopen", fake)
    data, filename = video_gen.generate_video("a red balloon", timeout=30)
    assert filename == "video.mp4"
    assert data == b"FAKEVIDEO" * 300
    join_body = fake.seen["join_body"]
    assert join_body["data"][0] == "a red balloon"
    assert join_body["data"][2] == "1"  # sabse chhoti duration — kam quota
    assert join_body["fn_index"] == 0


def test_video_gen_quota_error(monkeypatch):
    fake = make_gradio_urlopen(sse_payload=SSE_QUOTA)
    monkeypatch.setattr("urllib.request.urlopen", fake)
    with pytest.raises(video_gen.VideoGenError) as exc:
        video_gen.generate_video("a red balloon", timeout=30)
    assert "quota" in exc.value.reason.lower()
    assert "HF_TOKEN" in exc.value.reason


def test_video_gen_join_http_error(monkeypatch):
    fake = make_gradio_urlopen(join_status=402)
    monkeypatch.setattr("urllib.request.urlopen", fake)
    with pytest.raises(video_gen.VideoGenError):
        video_gen.generate_video("a red balloon", timeout=30)


def test_video_gen_timeout_no_completion(monkeypatch):
    fake = make_gradio_urlopen(
        sse_payload=b'data: {"msg":"estimation","event_id":"e1","rank":1}\n\n'
    )
    monkeypatch.setattr("urllib.request.urlopen", fake)
    with pytest.raises(video_gen.VideoGenError) as exc:
        video_gen.generate_video("a red balloon", timeout=5)
    assert "time par nahi bana" in exc.value.reason


def test_video_gen_empty_prompt():
    with pytest.raises(video_gen.VideoGenError):
        video_gen.generate_video("   ")


def test_video_gen_too_big(monkeypatch):
    monkeypatch.setattr(video_gen, "MAX_VIDEO_BYTES", 100)
    fake = make_gradio_urlopen(video_bytes=b"x" * 200)
    monkeypatch.setattr("urllib.request.urlopen", fake)
    with pytest.raises(video_gen.VideoGenError) as exc:
        video_gen.generate_video("a red balloon", timeout=30)
    assert "bada hai" in exc.value.reason


# --- video worker (thread) ---


class FakeBot:
    instances = []

    def __init__(self, token=None):
        self.token = token
        self.sent_videos = []
        self.sent_messages = []
        FakeBot.instances.append(self)

    async def send_video(self, chat_id=None, video=None, filename=None,
                         caption=None, **kwargs):
        data = video.read() if hasattr(video, "read") else video
        self.sent_videos.append((chat_id, data, filename, caption))

    async def send_message(self, chat_id=None, text=None, **kwargs):
        self.sent_messages.append((chat_id, text))


@pytest.fixture(autouse=True)
def clear_fake_bots():
    FakeBot.instances.clear()
    yield
    FakeBot.instances.clear()


def test_video_worker_sends_video(monkeypatch):
    monkeypatch.setattr(
        video_gen, "generate_video", lambda prompt, **kw: (b"FAKEVIDEO" * 300, "video.mp4")
    )
    monkeypatch.setattr("telegram.Bot", FakeBot)
    bot._video_gen_worker("tok123", 5802852969, "gravity")
    assert len(FakeBot.instances) == 1
    sent = FakeBot.instances[0].sent_videos
    assert len(sent) == 1
    chat_id, data, filename, caption = sent[0]
    assert chat_id == 5802852969
    assert data == b"FAKEVIDEO" * 300
    assert filename == "video.mp4"
    assert "gravity" in caption


def test_video_worker_quota_error_sends_note(monkeypatch):
    def boom(prompt, **kw):
        raise video_gen.VideoGenError("🎬 Free GPU quota khatam (HF_TOKEN lagao)")

    monkeypatch.setattr(video_gen, "generate_video", boom)
    monkeypatch.setattr("telegram.Bot", FakeBot)
    bot._video_gen_worker("tok123", 5802852969, "gravity")
    assert len(FakeBot.instances) == 1
    sent = FakeBot.instances[0].sent_messages
    assert len(sent) == 1
    assert "quota" in sent[0][1]


def test_start_video_thread_skips_without_token(monkeypatch):
    monkeypatch.setattr(bot, "BOT_TOKEN", "")

    def boom(*args, **kwargs):
        raise AssertionError("thread start nahi hona chahiye")

    monkeypatch.setattr("threading.Thread", boom)
    upd = FakeUpdate("/video gravity")
    bot._start_video_gen_thread(upd, "gravity")  # no crash, no thread


def test_start_video_thread_starts_with_token(monkeypatch):
    monkeypatch.setattr(bot, "BOT_TOKEN", "tok123")
    started = {}

    class FakeThread:
        def __init__(self, target=None, args=None, daemon=None):
            started["target"] = target
            started["args"] = args
            started["daemon"] = daemon

        def start(self):
            started["started"] = True

    monkeypatch.setattr("threading.Thread", FakeThread)
    upd = FakeUpdate("/video gravity")
    bot._start_video_gen_thread(upd, "gravity")
    assert started["started"] is True
    assert started["daemon"] is True
    assert started["args"][1] == 5802852969
    assert started["args"][2] == "gravity"


# --- live: Pollinations text brain (no key) ---


@pytest.mark.live
def test_live_pollinations_text_brain():
    try:
        out = brain_mod.answer_with_pollinations("2+2 kya hai? Ek line me jawab do.")
    except Exception as e:
        pytest.skip(f"network fail: {e}")
    if not out:
        pytest.skip("Pollinations ne jawab nahi diya (rate limit ho sakta hai)")
    assert len(out) > 0
