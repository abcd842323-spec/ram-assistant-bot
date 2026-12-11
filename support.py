"""
Customer Support Bot — website widget + WhatsApp handoff (public, no PIN)

Ram ke customers ke liye: website par chat widget, product/service ke
sawal-jawab, order lead capture (Telegram par Ram ko turant alert),
aur WhatsApp handoff (poori baat-cheet ka summary ke saath).

Market bots se aage:
- AI brain (Gemini free) + instant FAQ fast-path (bina AI call ke,
  turant jawab, quota bachta hai)
- Customer ki bhasha khud pehchanta hai (Hindi / Hinglish / English)
- Order intent pehchanta hai, naam + phone number leta hai, aur
  Ram ko Telegram par turant lead bhej deta hai
- WhatsApp button: customer ek tap me Ram se WhatsApp par judta hai,
  chat ka summary message me pehle se likha hota hai
- Sirf knowledge base ke facts bolta hai — price/discount/delivery
  kabhi invent nahi karta; pata na ho to WhatsApp par bhejta hai

Routes (render_app.py me wire hain):
  POST /api/support  {message, history:[{role,text}], page}
  GET  /widget.js    embeddable chat widget (kisi bhi site par)
  GET  /support      demo page

Embed (kisi bhi website ke </body> se pehle):
  <script src="https://ram-assistant-bot.onrender.com/widget.js" defer></script>
"""
import json
import os
import re
import urllib.request

WHATSAPP_NUMBER = "918543083014"
UPI_ID = "8543083014@mbk"

# ---------------------------------------------------------------- KB ---
# Sirf sach facts. Price badle to yahin badlo — bot yahi bolega.
KNOWLEDGE = """
BUSINESS: Mahesh Kumar — Digital Services. Kids learning products,
free online tools, aur local digital services. Contact WhatsApp:
+91 8543083014. Payment UPI: 8543083014@mbk.

PRODUCTS:
1. Christmas Activity Pack 2026 — 10 A4 printable pages (coloring,
   tracing, counting, maze, matching) toddlers/kids ke liye.
   Price: India ₹149 (UPI), International $5.
   Buy: https://payhip.com/b/MGYKs ya WhatsApp par order karein.
   Delivery: payment ke baad PDF email/WhatsApp par bheja jata hai.
2. Hindi + English Toddler Printable Pack — 20 pages.
   Price: ₹149 (UPI), International $5. Buy: https://payhip.com/GoodMorningKids
   Delivery: payment ke baad PDF email/WhatsApp par.
3. Pet Christmas Tree Cape — pets ke liye Christmas cape, Size M.
   Price: $24.99, sirf US delivery, 7-15 din me pahunchta hai.
   Christmas se pehle delivery ka vaada NAHI hai.
   Order page: https://abcd842323-spec.github.io/pet-tree-cape/

FREE TOOLS (bilkul free, bina signup):
- 40+ free online tools: EMI Calculator, PPF Calculator, BMI, Age,
  Percentage, Unit Converter, Image Compressor aur bahut kuch.
  https://abcd842323-spec.github.io/ aur
  https://free-online-tools-daily.blogspot.com/

SERVICES (sab online kaam — poora India + bahar ke clients):
- Website banana (business/hotel/shop): ₹4,999 se shuru; hotel website ₹7,999
- Google Business Profile setup: ₹999 se; monthly management ₹1,499/month
- WhatsApp Business setup: ₹999; WhatsApp/website chatbot: ₹1,999 se
- Combo (Google profile + WhatsApp + one-page website): ₹4,999 se shuru
- Social media management (Facebook/Instagram/YouTube posts, reels)
- Video editing aur YouTube thumbnail design
- Logo aur branding design (shop/hospital/business ke liye)
- Content writing (blog, product description, SEO articles)
- Kids printable/worksheet design (custom order par)
- Online Hindi classes (bachon aur bahar ke students ke liye)
- Data entry aur online form/profile setup ka kaam
- Jinke rate upar nahi diye, unka rate kaam dekhkar pehle bata diya
  jata hai — bina bataye koi charge nahi.
- Terms: 50% advance, baaki kaam hone par. Website delivery 4-5 din.
- Sample website: https://abcd842323-spec.github.io/ganga-view-guest-house/

HINDI SEEKHO APP (Hindi seekhne ke liye):
- Lessons 1-2 bilkul free hain. Paid plans ₹500 se shuru hote hain.
- Payment UPI se hota hai, payment ke baad lessons unlock ho jate hain.
- App: https://abcd842323-spec.github.io/hindi-seekho-app/

CREATOR AGENCY:
- Mahesh Kumar Creator Agency — creators ke liye brand deals.
  Joining fee ₹11. Join: https://abcd842323-spec.github.io/good-morning-kids-agency-join/

ORDER KAISE KAREIN:
- WhatsApp +91 8543083014 par product ka naam bhejein, ya yahin chat
  me apna naam aur mobile number de dein — hum khud contact karenge.
- India me UPI (8543083014@mbk) se payment, bahar ke customers
  Payhip/PayPal se.
- Digital product (PDF pack) payment ke baad email/WhatsApp par milta hai.
"""

SYSTEM_PROMPT = (
    "Tum Mahesh Kumar ke customer support assistant ho. "
    "Customer se polite aur dostana andaz me baat karo. "
    "Customer jis bhasha me likhe, usi me jawab do — Hindi (Devanagari), "
    "Hinglish (Roman Hindi) ya English. Jawab chhota rakho: 2-4 lines, "
    "zyada lamba nahi. Sirf neeche diye gaye facts bolo — price, discount, "
    "delivery time ya koi vaada kabhi invent mat karo. Jo pata na ho, seedha "
    "keh do ki ye jaankari abhi nahi hai aur WhatsApp +91 8543083014 par "
    "poochne ko kaho. Customer order karna chahe to uska naam aur mobile "
    "number maango aur kaho ki hum khud contact karenge; payment ke liye "
    "UPI 8543083014@mbk batao. Kabhi mat kaho ki tum AI ya bot ho — tum "
    "support team ho. Koi personal jaankari (password, OTP, PIN) kabhi mat maango.\n\n"
    "FACTS:\n" + KNOWLEDGE
)

GREETING = (
    "Namaste! 🙏 Main Mahesh Kumar ki support team se hun. "
    "Kids printable packs, free tools, ya website/Google profile service — "
    "kuch bhi poochiye. Order karna ho to bas bata dijiye!"
)

QUICK_REPLIES = [
    "Christmas Pack ka price?",
    "Order kaise karun?",
    "Website banwane ka charge?",
    "Free tools kahan hain?",
]

# ------------------------------------------------------------ FAQ fast ---
# Common sawal — bina AI call ke turant jawab (quota + time dono bachta hai)
_FAQ = [
    (
        ("hindi seekho", "hindi lesson", "learn hindi", "hindi sikh"),
        "Hindi Seekho App me Lessons 1-2 bilkul free hain, paid plans "
        "₹500 se shuru hote hain. Payment UPI se hota hai aur payment "
        "ke baad lessons unlock ho jate hain. Yahan try karein: "
        "https://abcd842323-spec.github.io/hindi-seekho-app/ 🙏",
    ),
    (
        ("christmas pack", "christmas activity"),
        "Christmas Activity Pack 2026 — 10 A4 printable pages (coloring, "
        "tracing, counting, maze) sirf ₹149 me (India, UPI). Bahar ke "
        "customers ke liye $5. Yahan se le sakte hain: "
        "https://payhip.com/b/MGYKs — ya yahin apna naam aur number de "
        "dijiye, hum khud contact karenge. Payment ke baad PDF "
        "email/WhatsApp par mil jayega. 🎄",
    ),
    (
        ("printable pack", "toddler pack", "hindi pack", "worksheet"),
        "Hindi + English Toddler Printable Pack — 20 pages, ₹149 (UPI) "
        "ya $5 international. Buy: https://payhip.com/GoodMorningKids "
        "Payment ke baad PDF email/WhatsApp par bhej diya jata hai.",
    ),
    (
        ("how to order", "how do i order", "how can i order"),
        "Ordering is easy: for the Pet Christmas Tree Cape, use the "
        "order form here: https://abcd842323-spec.github.io/pet-tree-cape/ "
        "For kids printable packs, buy on Payhip: "
        "https://payhip.com/GoodMorningKids — or message us on "
        "WhatsApp +91 8543083014 and we will help you directly. ✅",
    ),
    (
        ("order kaise", "kaise order", "buy kaise", "kharid"),
        "Order bahut asaan hai: yahin chat me apna naam aur mobile "
        "number de dijiye, hum khud contact karenge. Ya WhatsApp "
        "+91 8543083014 par product ka naam bhej dijiye. Payment UPI "
        "8543083014@mbk par hota hai, uske baad PDF email/WhatsApp "
        "par mil jata hai. ✅",
    ),
    (
        ("payment", "upi", "pay kaise", "paise kaise"),
        "Payment UPI se hota hai: 8543083014@mbk (India). Bahar ke "
        "customers Payhip/PayPal se pay kar sakte hain: "
        "https://payhip.com/GoodMorningKids",
    ),
    (
        ("website", "google profile", "google business", "chatbot banwana",
         "service", "charge", "rate kya"),
        "Local business services: Google Business Profile ₹999 se, "
        "WhatsApp Business setup ₹999, WhatsApp chatbot ₹1,999, aur "
        "poora combo (Google profile + WhatsApp + one-page website) "
        "₹4,999 se shuru. 50% advance, baaki kaam hone par, 4-5 din me "
        "taiyaar. Sample: https://abcd842323-spec.github.io/ganga-view-guest-house/ "
        "Apna naam aur number de dijiye, hum khud call/message karenge.",
    ),
    (
        ("free tool", "tools kahan", "calculator"),
        "40+ free online tools bilkul free hain, bina signup: EMI, PPF, "
        "BMI, Age, Percentage calculator, Unit Converter, Image "
        "Compressor aur bahut kuch — https://abcd842323-spec.github.io/ 🧮",
    ),
    (
        ("agency", "brand deal", "creator join"),
        "Mahesh Kumar Creator Agency creators ko brand deals "
        "dilati hai. Joining fee sirf ₹11 hai. Yahan join karein: "
        "https://abcd842323-spec.github.io/good-morning-kids-agency-join/",
    ),
    (
        ("cape", "pet christmas", "dog cape", "cat cape"),
        "Pet Christmas Tree Cape — Size M, $24.99, US delivery only "
        "(7-15 days). Please note: delivery before Christmas is not "
        "promised. Order page: "
        "https://abcd842323-spec.github.io/pet-tree-cape/",
    ),
    (
        ("contact", "phone number", "whatsapp number", "baat karni"),
        "Aap humse WhatsApp par seedha baat kar sakte hain: "
        "+91 8543083014. Ya yahin apna number de dijiye, hum khud "
        "contact karenge. 🙏",
    ),
]


def faq_answer(message):
    """Common sawal ka turant jawab, warna None (AI brain jawab dega)."""
    text = message.lower()
    for keywords, answer in _FAQ:
        if any(k in text for k in keywords):
            return answer
    return None


# --------------------------------------------------------- lead capture ---
_PHONE_RE = re.compile(r"(?:\+?91[\s-]?)?([6-9]\d{4}[\s-]?\d{5})\b")
_ORDER_WORDS = (
    "order", "kharid", "buy", "chahiye", "lena hai", "book", "mangwana",
    "bhej do", "send kar", "price", "rate",
)


def find_phone(text):
    m = _PHONE_RE.search(text or "")
    return re.sub(r"[\s-]", "", m.group(1)) if m else None


def looks_like_order(text):
    t = (text or "").lower()
    return any(w in t for w in _ORDER_WORDS)


def notify_ram_lead(phone, message, page=""):
    """Naya lead Ram ko Telegram par turant bhejo. Fail ho to chup raho
    (customer ko kabhi error mat dikhao)."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    owner = os.environ.get("OWNER_ID", "").strip()
    if not token or not owner:
        return False
    text = (
        "🛎️ Naya customer lead (website chat)\n"
        f"Phone: +91 {phone}\n"
        f"Message: {message[:300]}\n"
        f"Page: {page or '-'}\n"
        f"WhatsApp: https://wa.me/91{phone}"
    )
    try:
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=json.dumps({"chat_id": owner, "text": text}).encode(),
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req, timeout=10)
        return True
    except Exception:
        return False


# ----------------------------------------------------------------- chat ---
def build_user_prompt(message, history):
    """History ke saath prompt — bot ko pichli baat yaad rahe."""
    lines = []
    for turn in (history or [])[-6:]:
        role = "Customer" if turn.get("role") == "user" else "Support"
        lines.append(f"{role}: {str(turn.get('text', ''))[:300]}")
    lines.append(f"Customer: {message}")
    lines.append("Support ka jawab (chhota, customer ki bhasha me):")
    return "\n".join(lines)


def answer(message, history=None, page=""):
    """Customer ke sawal ka jawab. Returns dict:
    {reply, lead: bool} — lead True matlab Ram ko alert gaya."""
    message = (message or "").strip()
    phone = find_phone(message)
    lead = False
    if phone:
        lead = notify_ram_lead(phone, message, page)
        notify_gmail_lead(phone, message, page)
        return {
            "reply": (
                "Dhanyavaad! 🙏 Aapka number mil gaya hai — hum jald hi "
                "aapko WhatsApp/call par contact karenge. Tab tak kuch "
                "aur poochna ho to yahin pooch lijiye."
            ),
            "lead": lead,
        }
    low = message.lower()
    if any(w in low for w in ("payment kar diya", "payment ho gaya",
                              "pay kar diya", "paid")):
        return {
            "reply": (
                "Bahut dhanyavaad! 🙏 PDF bhejne ke liye bas apna "
                "naam aur mobile number (ya email) yahin likh "
                "dijiye. Payment verify karke hum turant PDF "
                "WhatsApp/email par bhej denge."
            ),
            "lead": False,
        }
    if "invoice" in low or "bill" in low:
        key2 = find_product(message) or "christmas"
        p2 = PRODUCTS[key2]
        inv = create_invoice(p2["name"], p2["price_inr"])
        return {
            "reply": (
                f"Aapka invoice taiyaar hai 🧾 Invoice No. {inv['id']} — "
                f"{BASE_URL}/invoice/{inv['token']} "
                "Is link par invoice khulega, print/download bhi ho "
                "jayega. Naam ke saath invoice chahiye to apna naam "
                "aur number de dijiye."
            ),
            "lead": False,
        }
    key = find_product(message)
    if key:
        p = PRODUCTS[key]
        return {
            "reply": (
                f"{p['name']} — {p['desc']}. "
                f"Price ₹{p['price_inr']} (India) / ${p['price_usd']} "
                "(International). Neeche card me photo aur payment "
                "QR diya hai — scan karke pay kar sakte hain, ya "
                "apna naam aur number de dijiye, hum khud contact "
                "karenge. Payment ke baad PDF email/WhatsApp par "
                "mil jayega. 🎁"
            ),
            "lead": False,
            "card": product_card(key),
        }
    faq = faq_answer(message)
    if faq:
        return {"reply": faq, "lead": False}
    try:
        import brain as brain_mod

        text = brain_mod.answer_raw(
            build_user_prompt(message, history), system=SYSTEM_PROMPT
        )
    except Exception:
        text = None
    if not text:
        text = (
            "Maaf kijiye, abhi jawab dene me dikkat ho rahi hai. 🙏 "
            "Aap WhatsApp +91 8543083014 par seedha pooch sakte hain, "
            "ya apna naam aur number yahin de dijiye — hum khud "
            "contact karenge."
        )
    return {"reply": text.strip(), "lead": False}


# ------------------------------------------------------- product cards ---
BASE_URL = "https://ram-assistant-bot.onrender.com"
PAYPAL_EMAIL = "maheshkumar083014@gmail.com"

PRODUCTS = {
    "christmas": {
        "name": "Christmas Activity Pack 2026",
        "desc": "10 A4 printable pages — coloring, tracing, counting, maze",
        "price_inr": 149,
        "price_usd": 5,
        "image": BASE_URL + "/widget-assets/christmas-pack.jpg",
        "buy_link": "https://payhip.com/b/MGYKs",
        "keywords": ("christmas pack", "christmas activity", "santa pack"),
    },
    "toddler": {
        "name": "Hindi + English Toddler Printable Pack",
        "desc": "20 pages — Hindi + English rhymes, tracing, coloring",
        "price_inr": 149,
        "price_usd": 5,
        "image": BASE_URL + "/widget-assets/avatar.png",
        "buy_link": "https://payhip.com/GoodMorningKids",
        "keywords": ("printable pack", "toddler pack", "hindi pack", "worksheet"),
    },
}


def upi_qr_url(amount, note):
    """UPI payment QR (amount ke saath) — customer scan karke pay kare."""
    import urllib.parse

    upi = (
        f"upi://pay?pa={UPI_ID}&pn=Mahesh%20Kumar"
        f"&am={amount}&cu=INR&tn={urllib.parse.quote(note)}"
    )
    return (
        "https://api.qrserver.com/v1/create-qr-code/?size=240x240&data="
        + urllib.parse.quote(upi)
    )


def product_card(key):
    p = PRODUCTS[key]
    return {
        "name": p["name"],
        "desc": p["desc"],
        "price_label": f"₹{p['price_inr']} (India) · ${p['price_usd']} (International)",
        "image": p["image"],
        "buy_link": p["buy_link"],
        "payment": {
            "upi_id": UPI_ID,
            "amount_inr": p["price_inr"],
            "qr_url": upi_qr_url(p["price_inr"], p["name"]),
            "paypal_email": PAYPAL_EMAIL,
            "payhip_link": p["buy_link"],
        },
    }


def find_product(message):
    text = (message or "").lower()
    for key, p in PRODUCTS.items():
        if any(k in text for k in p["keywords"]):
            return key
    return None


def notify_gmail_lead(phone, message, page=""):
    """Lead ki copy Gmail par bhi (FormSubmit — pehle se activated hai).
    Fail ho to chup raho, Telegram alert main hai."""
    try:
        data = json.dumps({
            "name": "Website Chat Lead",
            "phone": "+91 " + phone,
            "message": message[:300],
            "page": page or "-",
            "_subject": "Naya customer lead — website chat",
        }).encode()
        req = urllib.request.Request(
            "https://formsubmit.co/ajax/abcd842323@gmail.com",
            data=data,
            headers={"Content-Type": "application/json",
                     "Accept": "application/json"},
        )
        urllib.request.urlopen(req, timeout=10)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- invoice ---
import base64
import datetime
import hashlib
import hmac
import json
import secrets

_INVOICES = {}


def _invoice_secret():
    # Render restart/redeploy par in-memory invoice mar jata tha (link 404).
    # Isliye invoice ki jaankari signed token me link ke andar hi rehti hai;
    # secret pehle se maujood env se aata hai, naya setup nahi chahiye.
    return (
        os.environ.get("INVOICE_SECRET", "").strip()
        or os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        or os.environ.get("CHAT_PIN", "").strip()
        or "mahesh-kumar-invoice-dev"
    ).encode()


def _invoice_token(inv):
    payload = base64.urlsafe_b64encode(
        json.dumps(inv, ensure_ascii=False, separators=(",", ":")).encode()
    ).decode().rstrip("=")
    sig = hmac.new(_invoice_secret(), payload.encode(), hashlib.sha256).hexdigest()[:32]
    return inv["id"] + "." + payload + "." + sig


def create_invoice(item_name, amount_inr, customer_name="", customer_phone=""):
    """Professional invoice banao — link customer ko chat me milta hai,
    print/download ho sakta hai. Ram ko lead alert alag se jata hai."""
    inv_id = "MK-" + datetime.date.today().strftime("%Y%m%d") + "-" + secrets.token_hex(3).upper()
    inv = {
        "id": inv_id,
        "date": datetime.date.today().strftime("%d %B %Y"),
        "item": item_name,
        "amount": amount_inr,
        "customer_name": customer_name or "Customer",
        "customer_phone": customer_phone,
    }
    _INVOICES[inv_id] = inv
    return dict(inv, token=_invoice_token(inv))


def get_invoice(inv_id):
    if inv_id in _INVOICES:
        return _INVOICES[inv_id]
    # Signed token wala link: server restart ke baad bhi khulta hai,
    # aur amount/naam badla jaye to signature match nahi hota.
    parts = str(inv_id).split(".")
    if len(parts) != 3:
        return None
    _readable_id, payload, sig = parts
    expected = hmac.new(
        _invoice_secret(), payload.encode(), hashlib.sha256
    ).hexdigest()[:32]
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        padded = payload + "=" * (-len(payload) % 4)
        inv = json.loads(base64.urlsafe_b64decode(padded.encode()).decode())
    except Exception:
        return None
    if not isinstance(inv, dict) or inv.get("id") != _readable_id:
        return None
    return inv


def invoice_html(inv):
    qr = upi_qr_url(inv["amount"], "Invoice " + inv["id"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Invoice {inv['id']} — Mahesh Kumar</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:#eef1f6;color:#16213a}}
.sheet{{max-width:720px;margin:28px auto;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 12px 40px rgba(10,20,50,.16)}}
.head{{background:linear-gradient(120deg,#0b1026,#1b2a52);color:#fff;padding:26px 30px;display:flex;align-items:center;gap:16px}}
.head img{{width:64px;height:64px;border-radius:14px}}
.head h1{{margin:0;font-size:26px;letter-spacing:.4px}}
.head p{{margin:3px 0 0;color:#c9d4f2;font-size:14px}}
.gold{{height:5px;background:linear-gradient(90deg,#b8860b,#f2c94c,#b8860b)}}
.body{{padding:26px 30px}}
.meta{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;font-size:14px;color:#445}}
.meta b{{color:#16213a}}
table{{width:100%;border-collapse:collapse;margin:22px 0}}
th{{text-align:left;background:#f2f5fb;padding:12px;font-size:13px;text-transform:uppercase;letter-spacing:.6px;color:#5a6a8a}}
td{{padding:14px 12px;border-bottom:1px solid #e6ebf5;font-size:15px}}
.total{{text-align:right;font-size:20px;font-weight:800;color:#0b1026}}
.pay{{display:flex;gap:22px;align-items:center;flex-wrap:wrap;background:#f8fafd;border:1px solid #e6ebf5;border-radius:14px;padding:18px}}
.pay img{{width:150px;height:150px}}
.pay p{{margin:4px 0;font-size:14px;color:#334}}
.foot{{padding:18px 30px 26px;font-size:13px;color:#778;text-align:center}}
.btn{{display:block;margin:0 auto 26px;background:#0b1026;color:#f2c94c;border:0;border-radius:999px;padding:13px 30px;font-size:15px;font-weight:700;cursor:pointer}}
@media print{{.btn{{display:none}}body{{background:#fff}}.sheet{{box-shadow:none;margin:0}}}}
</style></head><body>
<div class="sheet">
<div class="head"><img src="/widget-assets/avatar.png" alt="">
<div><h1>Mahesh Kumar</h1><p>Digital Services · Robertsganj, Sonbhadra, UP 231216<br>WhatsApp +91 8543083014</p></div></div>
<div class="gold"></div>
<div class="body">
<div class="meta"><div>Invoice No.<br><b>{inv['id']}</b></div>
<div>Date<br><b>{inv['date']}</b></div>
<div>Billed To<br><b>{inv['customer_name']}</b>{('<br>+91 ' + inv['customer_phone']) if inv['customer_phone'] else ''}</div></div>
<table><tr><th>Description</th><th style="text-align:right">Amount</th></tr>
<tr><td>{inv['item']}</td><td style="text-align:right">₹{inv['amount']:,}</td></tr>
<tr><td class="total">Total</td><td class="total">₹{inv['amount']:,}</td></tr></table>
<div class="pay"><img src="{qr}" alt="UPI QR">
<div><p><b>Pay by UPI</b> — QR scan karein</p>
<p>UPI ID: <b>{UPI_ID}</b></p>
<p>PayPal (International): {PAYPAL_EMAIL}</p>
<p>Payment ke baad screenshot WhatsApp +91 8543083014 par bhej dein.</p></div></div>
</div>
<p class="foot">Thank you for your business! · Mahesh Kumar Digital Services</p>
<button class="btn" onclick="window.print()">🖨️ Print / Download Invoice</button>
</div></body></html>"""
