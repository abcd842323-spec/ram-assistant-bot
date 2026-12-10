"""
Ram Assistant Bot — built-in tools (free, no API key, no heavy deps)

Ye tools bot ko ASLI kaam karne dete hain — bina Gemini key ke bhi:
  /mausam <city> — Open-Meteo se live mausam (free, no key)
  /wiki <topic>  — Wikipedia se chhota summary (free, no key)
  /calc <expr>   — safe calculator (ast-based, koi eval() nahi)
  /time          — aaj ki date + IST time
  /kholo         — sites kholne ke buttons/links

Sirf stdlib urllib use hota hai — koi naya package nahi.
Network fail ho to har function Hinglish me seedha error deta hai,
bot crash nahi karta.
"""

import ast
import datetime
import html as html_mod
import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request

_USER_AGENT = {"User-Agent": "RamAssistantBot/1.0 (Ram Mahadev personal bot)"}

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

# --- HTTP helper ---


def _http_get_json(url, timeout=12):
    """GET karo, JSON parse karo. Network/HTTP error par exception raise karo."""
    req = urllib.request.Request(url, headers=_USER_AGENT)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


# --- Mausam (Open-Meteo, free, no key) ---

_WMO = {
    0: "saaf aasmaan ☀️",
    1: "halke baadal 🌤️",
    2: "aadhe baadal ⛅",
    3: "poora badal ☁️",
    45: "kohra 🌫️",
    48: "kohra (barf wala) 🌫️",
    51: "halki boondabaandi 🌦️",
    53: "boondabaandi 🌦️",
    55: "tez boondabaandi 🌦️",
    56: "halki jamne wali boondabaandi 🌧️",
    57: "jamne wali boondabaandi 🌧️",
    61: "halki baarish 🌧️",
    63: "baarish 🌧️",
    65: "tez baarish ⛈️",
    66: "jamne wali baarish 🌧️",
    67: "tez jamne wali baarish 🌧️",
    71: "halki barfbaari 🌨️",
    73: "barfbaari 🌨️",
    75: "tez barfbaari 🌨️",
    77: "barf ke daane 🌨️",
    80: "halki baarish (jhapke) 🌧️",
    81: "baarish (jhapke) 🌧️",
    82: "tez baarish (jhapke) 🌧️",
    85: "barfbaari (jhapke) 🌨️",
    86: "tez barfbaari (jhapke) 🌨️",
    95: "toofan ⛈️",
    96: "toofan + ole ⛈️",
    99: "toofan + tez ole ⛈️",
}


def geocode_city(city):
    """City ka naam -> {'name', 'country', 'latitude', 'longitude'} ya None
    (city nahi mili). Network fail par exception raise karta hai."""
    url = (
        "https://geocoding-api.open-meteo.com/v1/search?name="
        + urllib.parse.quote(city)
        + "&count=1&language=en&format=json"
    )
    data = _http_get_json(url)
    results = data.get("results") or []
    if not results:
        return None
    r = results[0]
    return {
        "name": r.get("name", city),
        "country": r.get("country", ""),
        "latitude": r.get("latitude"),
        "longitude": r.get("longitude"),
    }


def fetch_current_weather(latitude, longitude):
    """Open-Meteo current weather dict. Network fail par exception raise."""
    url = (
        "https://api.open-meteo.com/v1/forecast?latitude="
        + str(latitude)
        + "&longitude="
        + str(longitude)
        + "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
        + "&timezone=auto"
    )
    data = _http_get_json(url)
    return data.get("current") or {}


def weather_text(city):
    """Poora mausam jawab, Hinglish me. Kabhi exception nahi deta."""
    city = (city or "").strip() or "Sonbhadra"
    try:
        place = geocode_city(city)
    except Exception:
        return (
            "🌤️ Mausam dekh nahi paya — network problem hai. "
            "Thodi der baad /mausam " + city + " dobara try karo."
        )
    if not place:
        return (
            f"🌤️ '{city}' naam ki jagah nahi mili. "
            "Spelling check karke dobara try karo — jaise /mausam Varanasi"
        )
    try:
        cur = fetch_current_weather(place["latitude"], place["longitude"])
    except Exception:
        return (
            f"🌤️ {place['name']} ka mausam abhi nahi mil paya "
            "(network problem). Thodi der baad try karo."
        )
    temp = cur.get("temperature_2m")
    code = cur.get("weather_code")
    humidity = cur.get("relative_humidity_2m")
    wind = cur.get("wind_speed_10m")
    cond = _WMO.get(code, "mausam ki jaankari")
    place_name = place["name"]
    if place.get("country"):
        place_name += ", " + place["country"]
    lines = [f"🌤️ Mausam — {place_name}"]
    if temp is not None:
        lines.append(f"🌡️ Temperature: {temp}°C — {cond}")
    else:
        lines.append(f"☁️ Haal: {cond}")
    if humidity is not None:
        lines.append(f"💧 Humidity: {humidity}%")
    if wind is not None:
        lines.append(f"💨 Hawa: {wind} km/h")
    lines.append("\nSource: Open-Meteo (free, live).")
    return "\n".join(lines)


# --- Wikipedia summary (free, no key) ---


def fetch_wiki_summary(topic):
    """Wikipedia REST summary dict ya None (page nahi mila).
    Network fail par exception raise karta hai."""
    title = urllib.parse.quote(topic.strip().replace(" ", "_"))
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + title
    try:
        return _http_get_json(url)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def _shorten(text, limit=500):
    """Text ko ~limit chars tak chhota karo, poore sentence par kaato."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for sep in (". ", "। ", "\n"):
        idx = cut.rfind(sep)
        if idx > limit // 2:
            return cut[: idx + len(sep)].strip()
    return cut.rstrip() + "…"


def wiki_text(topic):
    """Wikipedia summary, Hinglish wrapper ke saath. Kabhi exception nahi deta."""
    topic = (topic or "").strip()
    if not topic:
        return "Likho: /wiki <topic> — jaise /wiki Taj Mahal"
    try:
        data = fetch_wiki_summary(topic)
    except Exception:
        return (
            "📚 Wikipedia se jawab nahi mil paya (network problem). "
            "Thodi der baad dobara try karo."
        )
    if not data:
        return (
            f"📚 '{topic}' par Wikipedia me kuch nahi mila. "
            "Spelling check karke dobara try karo."
        )
    extract = (data.get("extract") or "").strip()
    if not extract:
        return (
            f"📚 '{topic}' par Wikipedia me kuch nahi mila. "
            "Spelling check karke dobara try karo."
        )
    page = ((data.get("content_urls") or {}).get("desktop") or {}).get("page", "")
    out = "📚 " + _shorten(extract)
    if page:
        out += "\n\n🔗 " + page
    return out


# --- Calculator (safe, ast-based — eval() kabhi nahi) ---

_ALLOWED_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, ast.FloorDiv)
_MAX_EXPR_LEN = 120
_MAX_POWER = 1000


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("sirf numbers allowed hain")
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, _ALLOWED_BINOPS):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.Mod):
            return left % right
        if isinstance(node.op, ast.FloorDiv):
            return left // right
        if isinstance(node.op, ast.Pow):
            if abs(right) > _MAX_POWER:
                raise ValueError("power bahut bada hai")
            result = left ** right
            if isinstance(result, complex):
                raise ValueError("complex number nahi")
            return result
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _eval_node(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    raise ValueError("ye expression allowed nahi hai")


def calc_value(expr):
    """Expression ka number. Galat input par ValueError / ZeroDivisionError."""
    expr = (expr or "").strip().replace(",", "")
    if not expr:
        raise ValueError("khali expression")
    if len(expr) > _MAX_EXPR_LEN:
        raise ValueError("expression bahut lambi hai")
    tree = ast.parse(expr, mode="eval")
    result = _eval_node(tree)
    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("natija bahut bada hai")
    return result


def _format_number(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, float):
        return str(round(value, 4))
    return str(value)


def calc_text(expr):
    """Calculator ka jawab, Hinglish me. Kabhi exception nahi deta."""
    expr = (expr or "").strip()
    if not expr:
        return "Likho: /calc <expression> — jaise /calc 150000*15*7.1/100"
    try:
        result = calc_value(expr)
    except ZeroDivisionError:
        return "🧮 Zero se divide nahi kar sakte!"
    except (ValueError, SyntaxError):
        return (
            "🧮 Ye hisaab nahi kar paya. Sirf numbers aur + - * / % ** "
            "( ) allowed hain — jaise /calc 150*12"
        )
    except Exception:
        return "🧮 Hisaab karte waqt kuch gadbad ho gayi. Dobara try karo."
    return f"🧮 {expr} = {_format_number(result)}"


# --- /photo: Pollinations free image API (koi key nahi) ---

POLLINATIONS_MAX_BYTES = 8 * 1024 * 1024  # 8 MB se badi image mat lo


def fetch_pollinations_image(prompt, timeout=45):
    """Pollinations se image bytes lo — (bytes, content_type) ya None.

    Prompt khali ho to ValueError. Network/HTTP error par exception.
    Image nahi mili (galat content-type) to None.
    Pollinations free hai, koi key nahi chahiye — par kabhi kabhi
    slow ya down ho sakta hai, isliye timeout lamba hai."""
    prompt = (prompt or "").strip()
    if not prompt:
        raise ValueError("khali prompt")
    if len(prompt) > 300:
        prompt = prompt[:300]
    url = (
        "https://image.pollinations.ai/prompt/"
        + urllib.parse.quote(prompt)
        + "?width=1024&height=1024&nologo=true"
    )
    req = urllib.request.Request(url, headers=_USER_AGENT)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        content_type = (resp.headers.get("Content-Type") or "").split(";")[0].strip()
        if not content_type.startswith("image/"):
            return None
        data = resp.read(POLLINATIONS_MAX_BYTES + 1)
        if len(data) > POLLINATIONS_MAX_BYTES:
            return None
        if not data:
            return None
        return data, content_type


# --- Link intelligence: URL do, page padho, brain se jawab lo ---

_URL_RE = re.compile(r"https?://[^\s<>\")\]]+")
_MAX_PAGE_BYTES = 1_000_000
_MAX_PAGE_TEXT = 8000
_BROWSER_UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,text/plain,*/*",
    "Accept-Language": "en-US,en;q=0.9",
}


def extract_urls(text):
    """Message me se saare http(s) URLs nikalo."""
    return _URL_RE.findall(text or "")


def _strip_html_to_text(raw_html):
    """HTML -> saaf readable text. <title> aur meta description
    pehle nikaal lo (YouTube jaise JS-heavy pages par bhi title/
    description mil jata hai), phir tags hatao."""
    title = ""
    m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.S | re.I)
    if m:
        title = html_mod.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
    desc = ""
    for pat in (
        r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\'](.*?)["\']',
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
        r'<meta[^>]+content=["\'](.*?)["\'][^>]+property=["\']og:description["\']',
        r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']description["\']',
    ):
        m = re.search(pat, raw_html, re.S | re.I)
        if m:
            desc = html_mod.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
            if desc:
                break
    if not title:
        m = re.search(
            r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\'](.*?)["\']',
            raw_html,
            re.S | re.I,
        )
        if m:
            title = html_mod.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
    text = re.sub(r"<script.*?</script>", " ", raw_html, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_mod.unescape(text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    text = "\n".join(line.strip() for line in text.split("\n"))
    text = re.sub(r"\n{2,}", "\n", text).strip()
    return title, desc, text


def fetch_url_text(url, timeout=15):
    """URL fetch karke (title, text) do — text max ~8000 chars.
    Sirf HTML/plain-text pages. Fail ho to ValueError (Hinglish reason).
    Facebook login wall / JS-only page par text khaali aayega to bhi
    ValueError — bot crash nahi karta, seedha batata hai."""
    url = (url or "").strip()
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("ye link nahi lagta — http:// ya https:// se shuru hona chahiye")
    req = urllib.request.Request(url, headers=_BROWSER_UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            content_type = (resp.headers.get("Content-Type") or "").lower()
            if "text/html" not in content_type and "text/plain" not in content_type:
                raise ValueError("ye page padhne layak nahi hai (sirf HTML/text page khulta hai)")
            raw = resp.read(_MAX_PAGE_BYTES + 1)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 404):
            raise ValueError(
                "link khul nahi paya (HTTP " + str(e.code) + ") — "
                "site ne block kar diya ya login maang rahi hai"
            )
        raise ValueError("link khul nahi paya (HTTP " + str(e.code) + ")")
    except ValueError:
        raise
    except Exception:
        raise ValueError("link khul nahi paya (network problem ya site down hai)")
    try:
        html_text = raw.decode("utf-8", errors="replace")
    except Exception:
        raise ValueError("page ka text samajh nahi aaya")
    if "text/plain" in content_type:
        body = re.sub(r"[ \t]+", " ", html_text).strip()
        return "", body[:_MAX_PAGE_TEXT]
    title, desc, body = _strip_html_to_text(html_text)
    if desc and desc not in body[:500]:
        body = desc + "\n" + body
    body = body.strip()
    if len(body) < 40 and not title:
        raise ValueError(
            "page khula, par usme padhne layak text nahi mila — "
            "shayad login wall ya JS-only page hai"
        )
    return title, body[:_MAX_PAGE_TEXT]


def link_answer_prompt(url, title, text, question):
    """Brain ko bhejne wala prompt — page ka text + Ram ka sawal."""
    parts = [
        "Neeche ek web page ka text hai. Isi ke basis par jawab do — "
        "bahar ki jaankari mat jodo, aur galat fact mat banao.",
        "Link: " + url,
    ]
    if title:
        parts.append("Page title: " + title)
    parts.append("Page text:\n" + text)
    parts.append(
        "Ram ka sawal: " + (question or "Is page ke baare me short summary do — ye kya hai, aur isme khaas kya hai?")
    )
    parts.append("Hinglish me jawab do, 3-6 lines, seedha aur kaam ka.")
    return "\n\n".join(parts)


# --- IST time/date ---


def ist_time_text(now=None):
    """Aaj ki date + IST time. `now` test ke liye diya ja sakta hai."""
    now = now or datetime.datetime.now(IST)
    return "🕐 " + now.strftime("%A, %d %B %Y — %I:%M %p IST")


# --- /kholo links ---
# IMPORTANT honest limit: Telegram bot phone ki app khud nahi khol sakta.
# Ye sirf link/button bhejta hai — tap karne par site browser me khulti hai.

KHOLO_LINKS = [
    ("YouTube", "https://www.youtube.com/"),
    ("Google", "https://www.google.com/"),
    ("Gmail", "https://mail.google.com/"),
    ("Blogger", "https://www.blogger.com/"),
    ("Truelancer", "https://www.truelancer.com/"),
    ("GitHub", "https://github.com/"),
    ("Render", "https://dashboard.render.com/"),
    ("ChatGPT", "https://chatgpt.com/"),
    ("Claude", "https://claude.ai/"),
]

_KHOLO_ALIASES = {
    "yt": "YouTube",
    "youtube": "YouTube",
    "google": "Google",
    "gmail": "Gmail",
    "mail": "Gmail",
    "blogger": "Blogger",
    "blog": "Blogger",
    "truelancer": "Truelancer",
    "github": "GitHub",
    "render": "Render",
    "chatgpt": "ChatGPT",
    "chat gpt": "ChatGPT",
    "gpt": "ChatGPT",
    "claude": "Claude",
}


def find_kholo_link(name):
    """Naam se (name, url) dhoondho, warna None."""
    query = (name or "").strip().lower()
    if not query:
        return None
    want = _KHOLO_ALIASES.get(query, query)
    for link_name, url in KHOLO_LINKS:
        if want.lower() == link_name.lower() or want.lower() in link_name.lower():
            return (link_name, url)
    return None


KHOLO_NOTE = (
    "⚠️ Sachchai: Telegram bot tumhare phone ki app khud nahi khol sakta — "
    "wo sirf link bhej sakta hai. Button ya link par tap karo, "
    "site tumhare browser me khul jayegi."
)
