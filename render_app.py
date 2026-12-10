"""
Ram Assistant Bot — Render version (webhook, free Web Service)

Bot: (naya bot, @BotFather se banao) — sirf Ram ke liye (ID 5802852969)

Why Render, why webhook:
- Render free Web Services sleep after ~15 min idle and wake on the next
  request (cold start ~30-60s). A Telegram webhook wakes the service, so
  the bot still replies — the first message after idle can just be slow.
  A free keep-alive ping every ~10 min (e.g. UptimeRobot, or a Muse cron
  hitting GET /) keeps it awake inside the 750 free hrs/month.
- Render free tier has NO background workers, so polling (bot.py
  run_polling) cannot run here. This file is a Flask web app: Telegram
  POSTs updates to /webhook and each update is processed with the same
  handlers from bot.py (bot.register_handlers).

Deploy: README.md dekho.
"""
import asyncio
import os
import sys

# Run from the bot folder so data/ files load.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify

import bot as ram_bot

app = Flask(__name__)


def _process_update(data):
    """Build a fresh PTB Application, process one Telegram update, shut down."""
    from telegram import Update
    from telegram.ext import ApplicationBuilder

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN env var is not set on Render")

    async def _run():
        application = ApplicationBuilder().token(token).build()
        ram_bot.register_handlers(application)
        update = Update.de_json(data, application.bot)
        await application.initialize()
        try:
            await application.process_update(update)
        finally:
            await application.shutdown()

    asyncio.run(_run())


@app.route("/", methods=["GET"])
def health():
    try:
        n_skills = len(ram_bot.skillkit.load_skills())
    except Exception:
        n_skills = 0
    return jsonify(
        {"ok": True, "bot": "ram-assistant", "host": "render", "skills": n_skills}
    )


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    try:
        _process_update(data)
        return jsonify({"ok": True})
    except Exception as e:
        app.logger.exception("webhook failed")
        return jsonify({"ok": False, "error": str(e)}), 500


# Telegram sometimes posts to the root too if the URL was set without a path.
@app.route("/", methods=["POST"])
def webhook_root():
    return webhook()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
