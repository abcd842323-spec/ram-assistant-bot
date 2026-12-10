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

Mobile web chat (/chat):
- Ram mobile browser se bhi bot se baat kar sakta hai — Telegram khole
  bina. PIN-protected hai: Render env me CHAT_PIN set karo (koi bhi
  4-8 digit PIN, sirf Ram ko pata ho). PIN set nahi hai to /chat par
  setup instructions dikhte hain, brain nahi khulta.
- POST /api/chat {pin, message} -> brain ka jawab. Rate limit: 30/min
  per IP (in-memory). Ye chhota personal page hai — koi login system
  nahi, sirf PIN.

Deploy: README.md dekho.
"""
import asyncio
import hmac
import os
import sys
import time
from collections import deque

# Run from the bot folder so data/ files load.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, send_from_directory

import bot as ram_bot

app = Flask(__name__)

# --- Ram Assistant PWA — same origin, isliye /api/chat par CORS problem nahi ---
PWA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pwa")

# --- /chat rate limit: 30 requests/min per IP (in-memory) ---
_CHAT_RATE = {}
_CHAT_RATE_MAX = 30
_CHAT_RATE_WINDOW = 60


def _rate_limited(ip):
    """IP ne 1 min me 30 se zyada request ki? True = block karo."""
    now = time.time()
    hits = _CHAT_RATE.setdefault(ip, deque())
    while hits and hits[0] <= now - _CHAT_RATE_WINDOW:
        hits.popleft()
    if len(hits) >= _CHAT_RATE_MAX:
        return True
    hits.append(now)
    return False


def _client_ip():
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


_CHAT_HTML = """<!DOCTYPE html>
<html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ram Assistant — Chat</title>
<style>
body{font-family:sans-serif;max-width:560px;margin:0 auto;padding:16px;background:#f6f6f6}
h1{font-size:20px} #log{background:#fff;border:1px solid #ddd;border-radius:8px;
padding:12px;min-height:200px;max-height:60vh;overflow-y:auto;white-space:pre-wrap}
.me{color:#0b5fff}.bot{color:#222}
input,textarea{width:100%;padding:10px;margin:6px 0;border:1px solid #ccc;border-radius:8px;box-sizing:border-box}
button{padding:10px 18px;background:#0b5fff;color:#fff;border:0;border-radius:8px;font-size:16px}
small{color:#666}
</style></head><body>
<h1>🤖 Ram Assistant — Mobile Chat</h1>
<p><small>Sirf Ram ke liye. PIN wahi hai jo Render env me CHAT_PIN me set hai.</small></p>
<div id="log"></div>
<input id="pin" type="password" inputmode="numeric" placeholder="PIN (4-8 digit)" autocomplete="off">
<textarea id="msg" rows="3" placeholder="Apna sawal likho..."></textarea><br>
<button onclick="send()">Bhejo ➤</button>
<script>
const log=document.getElementById('log');
function add(who,text){log.innerHTML+='\\n<b class="'+who+'">'+who+':</b> '+text.replace(/</g,'&lt;')+'\\n';log.scrollTop=log.scrollHeight;}
async function send(){
  const pin=document.getElementById('pin').value.trim();
  const message=document.getElementById('msg').value.trim();
  if(!pin){add('bot','Pehle PIN daalo.');return;}
  if(!message){add('bot','Message khali hai.');return;}
  add('me',message); document.getElementById('msg').value='';
  try{
    const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({pin:pin,message:message})});
    const d=await r.json();
    add('bot', d.ok? d.answer : ('❌ '+(d.error||'kuch gadbad ho gayi')));
  }catch(e){ add('bot','❌ Network problem — dobara try karo.'); }
}
document.getElementById('msg').addEventListener('keydown',e=>{
  if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}
});
</script></body></html>"""

_CHAT_SETUP_HTML = """<!DOCTYPE html>
<html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ram Assistant — Chat setup</title>
<style>body{font-family:sans-serif;max-width:560px;margin:0 auto;padding:16px}</style>
</head><body>
<h1>🤖 Ram Assistant — Mobile Chat</h1>
<p><b>Chat abhi band hai — PIN set nahi hai.</b></p>
<p>Enable karne ke liye:</p>
<ol>
<li>Render → ram-assistant-bot → Environment → Add:<br>
<b>CHAT_PIN</b> = apna PIN (4-8 digit, sirf tumko pata ho)</li>
<li>Save karte hi service dobara deploy hogi.</li>
<li>Phir ye page kholo, PIN daalo, aur bot se baat karo.</li>
</ol>
<p>⚠️ PIN kabhi chat me mat bhejo, sirf Render ke Environment me daalo.
PIN ke bina koi bhi is page se bot ko message nahi bhej sakta.</p>
</body></html>"""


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


@app.route("/app/")
@app.route("/app/<path:filename>")
def pwa(filename="index.html"):
    # Ram Assistant PWA — same origin, isliye /api/chat par CORS problem nahi.
    return send_from_directory(PWA_DIR, filename)


@app.route("/", methods=["GET"])
def health():
    try:
        n_skills = len(ram_bot.skillkit.load_skills())
    except Exception:
        n_skills = 0
    return jsonify(
        {"ok": True, "bot": "ram-assistant", "host": "render", "skills": n_skills}
    )


@app.route("/chat", methods=["GET"])
def chat_page():
    """Mobile web chat page. PIN set nahi hai to setup instructions."""
    pin = os.environ.get("CHAT_PIN", "").strip()
    if not pin:
        return _CHAT_SETUP_HTML, 200
    return _CHAT_HTML, 200


@app.route("/api/chat", methods=["POST"])
def chat_api():
    """Mobile chat ka jawab — PIN check + rate limit + brain answer.

    Body: {"pin": "...", "message": "..."}
    Sirf Ram ke liye hai (PIN sirf use pata hai). Brain na ho to
    seedha error deta hai — kabhi khaali jawab nahi.
    """
    pin = os.environ.get("CHAT_PIN", "").strip()
    if not pin:
        return jsonify({"ok": False, "error": "Chat band hai — CHAT_PIN set nahi hai."}), 403
    if _rate_limited(_client_ip()):
        return (
            jsonify({"ok": False, "error": "Bahut jaldi-jaldi bhej rahe ho — 1 min ruk kar dobara try karo."}),
            429,
        )
    data = request.get_json(silent=True) or {}
    given_pin = str(data.get("pin", "")).strip()
    message = str(data.get("message", "")).strip()
    if not hmac.compare_digest(given_pin, pin):
        return jsonify({"ok": False, "error": "Galat PIN hai."}), 403
    if not message:
        return jsonify({"ok": False, "error": "Message khali hai."}), 400
    if len(message) > 2000:
        return jsonify({"ok": False, "error": "Message bahut lamba hai (2000 chars max)."}), 400
    try:
        answer = ram_bot.brain_mod.answer(message, kb_summary=ram_bot.KB_SUMMARY)
    except Exception:
        answer = None
    if not answer:
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "Brain abhi jawab nahi de paya — koi brain ON nahi hai "
                    "ya network/quota problem hai. Telegram bot par /brain se status dekho.",
                }
            ),
            503,
        )
    return jsonify({"ok": True, "answer": answer})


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
