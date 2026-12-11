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

from flask import Flask, request, jsonify, send_from_directory, Response

import bot as ram_bot
import support as support_mod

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


# --- Customer support bot (public widget, koi PIN nahi) ---
# Rate limit alag bucket: 15/min per IP (customer chat ke liye kaafi).
_SUPPORT_RATE = {}
_SUPPORT_RATE_MAX = 15
WIDGET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "support_widget")


def _support_rate_limited(ip):
    now = time.time()
    hits = _SUPPORT_RATE.setdefault(ip, deque())
    while hits and hits[0] <= now - _CHAT_RATE_WINDOW:
        hits.popleft()
    if len(hits) >= _SUPPORT_RATE_MAX:
        return True
    hits.append(now)
    return False


def _cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


@app.route("/api/support", methods=["POST", "OPTIONS"])
def support_api():
    """Website widget ka jawab — FAQ fast-path, phir AI brain, lead
    capture par Ram ko Telegram alert. Body: {message, history, page}"""
    if request.method == "OPTIONS":
        return _cors(Response("", status=204))
    if _support_rate_limited(_client_ip()):
        return _cors(jsonify({
            "ok": False,
            "reply": "Thoda ruk kar dobara bhejiye, ya WhatsApp "
                     "+91 8543083014 par pooch lijiye. 🙏",
        })), 429
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()[:500]
    history = data.get("history") or []
    page = str(data.get("page", ""))[:200]
    if not message:
        return _cors(jsonify({"ok": False, "reply": "Message khali hai."})), 400
    try:
        result = support_mod.answer(message, history=history, page=page)
    except Exception:
        app.logger.exception("support failed")
        result = {"reply": "Maaf kijiye, kuch dikkat ho gayi. WhatsApp "
                           "+91 8543083014 par pooch lijiye. 🙏", "lead": False}
    return _cors(jsonify({"ok": True, "reply": result["reply"],
                          "card": result.get("card")}))


@app.route("/widget.js", methods=["GET"])
def widget_js():
    resp = send_from_directory(WIDGET_DIR, "widget.js",
                               mimetype="application/javascript")
    resp.headers["Cache-Control"] = "public, max-age=300"
    return _cors(resp)


_SUPPORT_DEMO_HTML = """<!DOCTYPE html>
<html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mahesh Kumar — Digital Services</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:#0b1026;color:#e8ecf8}
.hero{max-width:760px;margin:0 auto;padding:46px 20px 8px;text-align:center}
.hero img{width:140px;height:140px;border-radius:32px;box-shadow:0 14px 40px rgba(242,201,76,.35);border:3px solid #f2c94c}
h1{font-size:38px;margin:18px 0 4px;color:#fff;letter-spacing:.5px}
.gold{color:#f2c94c}
.sub{font-size:17px;color:#b9c4e4;margin:6px 0 14px;line-height:1.55}
.badge{display:inline-block;background:#25d366;color:#fff;font-weight:700;font-size:13px;padding:6px 16px;border-radius:999px}
h2{max-width:760px;margin:36px auto 6px;padding:0 16px;font-size:24px;color:#fff}
.h2sub{max-width:760px;margin:0 auto;padding:0 16px;color:#93a3cc;font-size:15px}
.cards{max-width:760px;margin:18px auto;padding:0 16px;display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:16px}
.card{background:#141c3d;border:1px solid #26325e;border-radius:18px;overflow:hidden}
.card img{width:100%;display:block;aspect-ratio:3/2;object-fit:cover}
.card .bd{padding:16px}
.card b{display:block;font-size:17px;color:#f2c94c;margin-bottom:5px}
.card p{margin:0;font-size:14px;color:#c3cdea;line-height:1.55}
.price{margin-top:10px;font-weight:800;color:#fff;font-size:15px}
.list{max-width:760px;margin:18px auto;padding:0 16px;display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:12px}
.item{background:#141c3d;border:1px solid #26325e;border-radius:14px;padding:15px 16px;font-size:15px;color:#dbe3fa}
.item b{color:#f2c94c}
.steps{max-width:760px;margin:18px auto;padding:0 16px}
.step{display:flex;gap:14px;background:#141c3d;border:1px solid #26325e;border-radius:14px;padding:16px;margin-bottom:12px;align-items:flex-start}
.num{flex:none;width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#b8860b,#f2c94c);color:#0b1026;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:17px}
.step p{margin:2px 0 0;color:#c3cdea;font-size:14.5px;line-height:1.55}
.step b{color:#fff;font-size:16px}
.try{max-width:760px;margin:10px auto 20px;padding:0 16px;text-align:center;color:#b9c4e4;font-size:16px}
.chip{display:inline-block;background:#141c3d;border:2px solid #f2c94c;color:#f2c94c;font-weight:600;border-radius:999px;padding:9px 16px;margin:4px;font-size:14px}
.foot{text-align:center;padding:6px 16px 120px;color:#7d8db8;font-size:13px}
</style></head><body>
<div class="hero">
<img src="/widget-assets/avatar.png" alt="Mahesh Kumar">
<h1>Mahesh <span class="gold">Kumar</span></h1>
<p class="sub">Website, Google profile, WhatsApp chatbot, video editing,<br>
social media — aapke business ka saara online kaam, ek hi jagah.</p>
<span class="badge">🟢 Support abhi online hai</span>
</div>

<h2>Hamari <span class="gold">Services</span></h2>
<p class="h2sub">Jo kaam chahiye, neeche chat me bas likh dijiye — rate pehle bata diya jayega, koi chhupa charge nahi.</p>
<div class="cards">
<div class="card"><img src="/widget-assets/service-website.jpg" alt="">
<div class="bd"><b>Website + Google Profile</b>
<p>Business, hotel, shop ki professional website. Google par dukaan dikhegi, customer seedha call/WhatsApp karega.</p>
<div class="price">Website ₹4,999 se · Google Profile ₹999 se</div></div></div>
<div class="card"><img src="/widget-assets/service-video.jpg" alt="">
<div class="bd"><b>Video Editing + Thumbnail</b>
<p>YouTube video editing, Shorts/Reels, aur click laane wale thumbnails — channel growth ke liye.</p>
<div class="price">Rate kaam dekhkar, pehle bata diya jayega</div></div></div>
<div class="card"><img src="/widget-assets/service-social.jpg" alt="">
<div class="bd"><b>Social Media + Branding</b>
<p>Facebook/Instagram management, logo aur branding design, posts aur reels ki poori zimmedari.</p>
<div class="price">Logo/Branding · Monthly management uplabdh</div></div></div>
</div>

<div class="list">
<div class="item">💬 <b>WhatsApp Setup + Chatbot</b> — ₹999 / ₹1,999 se</div>
<div class="item">✍️ <b>Content Writing + SEO Article</b></div>
<div class="item">🎨 <b>Custom Design</b> — poster, printable, worksheet</div>
<div class="item">⌨️ <b>Data Entry</b> — online form/profile kaam</div>
<div class="item">🇮🇳 <b>Online Hindi Class</b> — bachon aur students ke liye</div>
<div class="item">🎄 <b>Kids Activity Packs</b> — ₹149 se, PDF turant</div>
</div>

<h2>Kaam kaise <span class="gold">hota hai?</span></h2>
<div class="steps">
<div class="step"><div class="num">1</div><div><b>Chat me batao</b>
<p>Neeche right corner me logo dabakar apna kaam likho. Bot rate aur samay turant batayega.</p></div></div>
<div class="step"><div class="num">2</div><div><b>50% advance, kaam shuru</b>
<p>UPI QR chat me hi milega, professional invoice ke saath. Baaki paisa kaam hone par.</p></div></div>
<div class="step"><div class="num">3</div><div><b>Delivery 4-5 din me</b>
<p>Website/service taiyaar karke di jayegi. Pasand na aaye to sudhaar bhi hoga.</p></div></div>
</div>


<h2>Sab kuch <span class="gold">ek jagah</span></h2>
<p class="h2sub">Free tools use karo, product dekho, channel se judo — sab yahin milega.</p>
<div class="list">
<a class="item" style="text-decoration:none" href="https://abcd842323-spec.github.io/" target="_blank" rel="noopener">🧮 <b>40+ Free Tools</b> — EMI, PPF, BMI, Image Compressor</a>
<a class="item" style="text-decoration:none" href="https://payhip.com/GoodMorningKids" target="_blank" rel="noopener">🎁 <b>Kids Printable Packs</b> — ₹149 se, PDF turant</a>
<a class="item" style="text-decoration:none" href="https://www.youtube.com/@StickmanWhatIf-b1e" target="_blank" rel="noopener">▶️ <b>Stickman What If</b> — roz naye science Shorts</a>
<a class="item" style="text-decoration:none" href="https://www.youtube.com/@StickmanMindset-b1e" target="_blank" rel="noopener">🧠 <b>Stickman Mindset</b> — psychology videos</a>
<a class="item" style="text-decoration:none" href="https://goodmorningkidsrhymes.blogspot.com/" target="_blank" rel="noopener">📝 <b>Blog</b> — tools, packs aur jaankari</a>
<a class="item" style="text-decoration:none" href="https://abcd842323-spec.github.io/good-morning-kids-agency-join/" target="_blank" rel="noopener">🤝 <b>Creator Agency</b> — brand deals ke liye judo</a>
<a class="item" style="text-decoration:none" href="https://abcd842323-spec.github.io/pet-tree-cape/" target="_blank" rel="noopener">🎄 <b>Pet Christmas Cape</b> — $24.99, US delivery</a>
<a class="item" style="text-decoration:none" href="https://wa.me/918543083014" target="_blank" rel="noopener">💬 <b>WhatsApp</b> — seedha baat karo</a>
</div>

<div class="try">
<p>👇 Chat kholo aur ye likhkar dekho:</p>
<span class="chip">Website banwane ka charge?</span>
<span class="chip">Video editing karwana hai</span>
<span class="chip">Invoice chahiye</span>
</div>
<p class="foot">Mahesh Kumar Digital Services · Robertsganj, Sonbhadra · WhatsApp +91 8543083014</p>
<script src="/widget.js?v=4" defer></script>
</body></html>"""


@app.route("/widget-assets/<path:filename>", methods=["GET"])
def widget_assets(filename):
    if not filename.endswith((".png", ".jpg", ".jpeg", ".webp")):
        return "Not found", 404
    resp = send_from_directory(WIDGET_DIR, filename)
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return _cors(resp)


@app.route("/invoice/<inv_id>", methods=["GET"])
def invoice_page(inv_id):
    inv = support_mod.get_invoice(inv_id)
    if not inv:
        return ("Invoice nahi mila — link purana ho sakta hai. "
                "WhatsApp +91 8543083014 par pooch lijiye.", 404)
    return support_mod.invoice_html(inv), 200


@app.route("/support", methods=["GET"])
def support_demo():
    return _SUPPORT_DEMO_HTML, 200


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
