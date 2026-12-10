"""bot.py ke tests — /madad text, fallback message, handler wiring,
brain key check, skillkit regression, render health endpoint."""
import bot
import brain as brain_mod
import skillkit


# --- /madad ---

ALL_COMMANDS = [
    "/start", "/help", "/madad", "/links", "/status",
    "/yaad", "/notes", "/remind", "/reminders", "/files",
    "/skills", "/skill", "/sikhao",
    "/mausam", "/wiki", "/calc", "/time", "/kholo",
    "/brain", "/photo", "/code", "/link", "/pdf", "/app", "/video", "/github", "/render",
]

BRAIN_KEYS = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY",
              "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]


def clear_brain_keys(monkeypatch):
    for key in BRAIN_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_madad_lists_all_commands():
    for cmd in ALL_COMMANDS:
        assert cmd in bot.MADAD_TEXT, cmd


def test_madad_states_honest_limits():
    assert "phone ki app" in bot.MADAD_TEXT
    assert "Claude Code" in bot.MADAD_TEXT
    assert "video RENDER karna" in bot.MADAD_TEXT
    # v3: bot link padh sakta hai, par login-wall sites nahi — wahi likha hai.
    assert "login wali sites kholna" in bot.MADAD_TEXT
    assert "EXPERIMENTAL free video" in bot.MADAD_TEXT


def test_help_mentions_madad():
    assert "/madad" in bot.HELP_TEXT
    assert "/mausam" in bot.HELP_TEXT
    assert "/kholo" in bot.HELP_TEXT


def test_welcome_mentions_new_tools():
    assert "/mausam" in bot.WELCOME_TEXT
    assert "/wiki" in bot.WELCOME_TEXT
    assert "/calc" in bot.WELCOME_TEXT
    assert "/kholo" in bot.WELCOME_TEXT
    assert "/madad" in bot.WELCOME_TEXT
    assert "/photo" in bot.WELCOME_TEXT
    assert "/code" in bot.WELCOME_TEXT
    assert "/video" in bot.WELCOME_TEXT
    assert "/brain" in bot.WELCOME_TEXT


# --- fallback message (key on/off) ---


def test_note_fallback_brain_off(monkeypatch):
    clear_brain_keys(monkeypatch)
    text = bot._note_fallback_text(3)
    assert "#3" in text
    assert "brain" in text
    assert "ON nahi hai" in text
    # v4.6: honest fallback — kabhi ye vaada nahi ki Muse check karke jawab dega.
    assert "Muse check karke" not in text
    assert "Muse se main chat" in text


def test_note_fallback_brain_on(monkeypatch):
    clear_brain_keys(monkeypatch)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-key")
    text = bot._note_fallback_text(3)
    assert "Muse check karke" not in text
    assert "Muse se main chat" in text
    assert "dobara try karo" in text
    assert "ON nahi hai" not in text


def test_note_fallback_other_brain_on(monkeypatch):
    # Gemini off, DeepSeek on — fallback bhi "brain ON" wala hona chahiye.
    clear_brain_keys(monkeypatch)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "dummy-key")
    text = bot._note_fallback_text(3)
    assert "Muse check karke" not in text
    assert "Muse se main chat" in text
    assert "ON nahi hai" not in text


def test_brain_has_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert brain_mod.has_key() is False
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    assert brain_mod.has_key() is True
    monkeypatch.setenv("GEMINI_API_KEY", "   ")
    assert brain_mod.has_key() is False


# --- handler wiring ---


def test_handlers_registered():
    class FakeApp:
        def __init__(self):
            self.handlers = []

        def add_handler(self, h):
            self.handlers.append(h)

    fake = FakeApp()
    bot.register_handlers(fake)

    from telegram.ext import CommandHandler, MessageHandler, CallbackQueryHandler

    commands = set()
    n_message = 0
    n_callback = 0
    for h in fake.handlers:
        if isinstance(h, CommandHandler):
            commands |= set(h.commands)
        elif isinstance(h, MessageHandler):
            n_message += 1
        elif isinstance(h, CallbackQueryHandler):
            n_callback += 1

    for cmd in [
        "start", "help", "madad", "links", "status",
        "yaad", "notes", "remind", "reminders", "files",
        "skills", "skill", "sikhao",
        "mausam", "wiki", "calc", "time", "kholo",
        "brain", "photo", "code", "video", "github", "render",
    ]:
        assert cmd in commands, cmd
    assert n_message >= 4  # document, photo, text, unknown command
    assert n_callback == 1


def test_kholo_keyboard_has_all_links():
    kb = bot._kholo_keyboard()
    total = sum(len(row) for row in kb.inline_keyboard)
    assert total == 9
    urls = [b.url for row in kb.inline_keyboard for b in row]
    assert "https://www.youtube.com/" in urls
    assert "https://mail.google.com/" in urls


# --- knowledge base + skills regression ---


def test_kb_answer_known_and_unknown():
    assert bot._kb_answer("ppf calculator kya hai") is not None
    assert bot._kb_answer("teepublic ticket kya hai") is not None
    assert bot._kb_answer("bilkul ajnabi sawal xyzqq") is None


def test_skillkit_seed_skills_intact():
    skills = skillkit.load_skills()
    names = [s["name"] for s in skills]
    assert "youtube-upload-checklist" in names
    assert "pinterest-pin-fix" in names
    assert "truelancer-job-check" in names
    assert skillkit.match_skill("youtube upload checklist kya hai", skills) is not None


# --- render webhook app smoke test ---


def test_render_app_health():
    import render_app

    client = render_app.app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ok"] is True
    assert data["bot"] == "ram-assistant"
    assert data["skills"] == 56  # 3 seed + 20 reel-batch skills + 1 claude-explore + 2 (puter, freellmapi) + 12 (reels #59-63) + 3 (reels #66-68) + 4 (reels #70, #71, #74, #75) + 11 (v4.7: reels #78, #79, #85, #90, #91 + security-testing #65, #76, #84, #87) (10 Dec 2026)
