"""
Ram Assistant — Personal Telegram Bot for Ram Mahadev
Bot: (naya bot, @BotFather se banao) — sirf Ram ke liye (Telegram ID 5802852969)

Ye bot Ram ka personal assistant hai — Good Morning Kids, Truelancer,
Fiverr, Upwork, LittleMRhymes, KDP aur testing sites ke baare me sawalon
ka jawab deta hai, notes/reminders save karta hai, aur bheji hui files
save karke rakhta hai. Jo sawal iske knowledge base me nahi hai, use ye
note ki tarah save kar leta hai (jawab ka vaada kiye bina — Ram Muse se
main chat me pooch sakta hai).

Kya NAHI karta: kisi aur ki website/app hack nahi karta, kisi ka data
nahi nikalta, koi scraping nahi karta — sirf Ram ke apne kaam ke liye hai.

Commands:
  /start      — welcome + kya-kya kar sakta hai
  /help       — saare commands (chhoti list)
  /madad      — POORI list, ek line me har kaam
  /links      — Ram ke important links
  /status     — sab kaam ka current status, ek jagah
  /yaad <text>    — note save karo
  /notes      — save kiye hue notes dikhao
  /remind <text>  — reminder save karo
  /reminders  — save kiye hue reminders dikhao
  /files      — save ki hui files dikhao
  /skills     — seekhi hui skills ki list
  /skill <naam>   — ek skill dekho
  /sikhao <naam> | <instructions> — nayi skill sikhao (turant live)
  /mausam <city>  — live mausam (Open-Meteo, free, no key)
  /wiki <topic>   — Wikipedia summary
  /calc <expr>    — safe calculator
  /time       — aaj ki date + IST time
  /kholo [naam]   — sites kholne ke buttons/links
  /brain      — kaun se AI brains ON hain (Gemini/Groq/OpenRouter/Pollinations/DeepSeek/OpenAI/Anthropic)
  /photo <prompt> — free AI image banao (Pollinations, koi key nahi)
  /code <task>    — brain se code likhwao, file bhejta hai
  /link <url> [sawal] — link do, bot page padh kar jawab/summary deta hai
  /pdf <topic>    — brain se structured PDF banao, file bhejta hai
  /app <idea>     — brain se single-file HTML app banao, file bhejta hai
  /video <topic>  — video PREP: Manim script + voiceover + shot list,
                    + EXPERIMENTAL free video try (HF ZeroGPU — quota
                    khatam ho to prep hi milti hai, honest note ke saath)
  /github repos   — GitHub repos + latest commit (GITHUB_PAT chahiye)
  /render status  — Render services + last deploy (RENDER_API_KEY chahiye)
  Photo ya document bhejo — data/files/ me save ho jayega
  Link wala message bhejo — bot page padh kar us par jawab deta hai
  Koi bhi text bhejo — pehle skills, phir link, phir knowledge base,
  phir (agar koi brain key hai) brain se jawab, warna note save

Honest limit: Telegram bot phone ki app khud nahi khol sakta — /kholo
sirf link/button bhejta hai, tap karne par site browser me khulti hai.
Render (free server) par video render nahi hota — /video pehle prep
banata hai, phir ek EXPERIMENTAL free video try karta hai (Hugging Face
ZeroGPU public Space — free quota sirf ~5 min/day, aksar khatam milti
hai; fail ho to prep hi kaam aati hai). Flow/Veo/Kling PAID hain.

Skills: skills/ folder me SKILL.md files hain. Ram /sikhao se nayi
skill sikhata hai — restart ke bina turant live ho jati hai.
Brain (multi-brain, sab optional): GEMINI_API_KEY (free) primary;
GROQ_API_KEY / OPENROUTER_API_KEY (free, no card) aur Pollinations
text (bina key ke, last-resort fallback) bhi try hote hain;
DEEPSEEK_API_KEY / OPENAI_API_KEY / ANTHROPIC_API_KEY (paid, Ram ki
marzi) set hon to wo bhi try hote hain — order Gemini -> Groq ->
OpenRouter -> Pollinations -> DeepSeek -> OpenAI -> Anthropic.
Hugging Face Inference API ko brain ke roop me wire NAHI kiya —
uske free credits Oct/Nov 2026 se band hain (calls 402 fail hote hain).
Koi key na ho ya call fail ho to chupchaap knowledge-base/skills
jawab par wapas aa jata hai.
Local health page: PC par `python bot.py --local` chalao to
http://127.0.0.1:8000/health par status milta hai.

SETUP (Ram ko karna hai):
  1. @BotFather par /newbot — naam + username do, token milega.
     Token yahan chat me MAT bhejo.
  2. Render par deploy karo (README.md dekho) aur env var set karo:
     TELEGRAM_BOT_TOKEN=<BotFather token>
  3. Webhook set karo (README.md me steps hain).

Security: TELEGRAM_BOT_TOKEN kabhi public mat karo, kabhi chat / group
me mat bhejo. Ye bot sirf Ram (Telegram ID 5802852969) ko jawab deta hai —
koi aur message kare to ignore karta hai.
"""

import asyncio
import io
import os
import re
import threading

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from store import store
import brain as brain_mod
import integrations
import pdfgen
import skillkit
import tools
import video_gen

# --- .env file (PC run): env var set ho to use, warna .env se lo ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_dotenv():
    path = os.path.join(BASE_DIR, ".env")
    if not os.path.isfile(path):
        return
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))
    except Exception:
        pass


def _sanitize_proxy_env():
    """httpx NO_PROXY me [::1] jaise IPv6 entries par crash karta hai
    (InvalidURL) — bot startup par hi gir jata hai. Aisi entries hata
    do; Telegram calls par koi farak nahi padta."""
    for key in ("NO_PROXY", "no_proxy"):
        val = os.environ.get(key, "")
        if "[" in val:
            os.environ[key] = ",".join(p for p in val.split(",") if "[" not in p)


_load_dotenv()
_sanitize_proxy_env()

# --- Config: env var se aata hai, yahan hardcode mat karo ---
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
OWNER_ID = int(os.environ.get("OWNER_ID", "5802852969"))  # Ram ki Telegram ID

DATA_DIR = os.path.join(BASE_DIR, "data")
FILES_DIR = os.path.join(DATA_DIR, "files")

os.makedirs(FILES_DIR, exist_ok=True)

# --- Links (Ram ke kaam ke) ---
BLOG_HOME = "https://goodmorningkidsrhymes.blogspot.com/"
BLOG_POST_15 = "https://goodmorningkidsrhymes.blogspot.com/2026/11/toddler-self-care-checklist-brush-wash.html"
PACK_POST = "https://goodmorningkidsrhymes.blogspot.com/2026/11/good-morning-routine-for-toddlers-free.html"
UPI_ID = "8543083014@mbk"
TRUELANCER = "https://www.truelancer.com/freelancer/rammahadev"
FIVERR_GIG = "https://www.fiverr.com/rammahadev89/write-an-seo-friendly-blog-post-for-your-blog-or-website"
UPWORK = "https://www.upwork.com/freelancers/~01c867dc246d6f73f0"
LITTLEMRHYMES = "https://www.youtube.com/@LittleMRhymes"
BHAI_740 = "https://www.youtube.com/@Bhai_740"
PINTEREST = "https://www.pinterest.com/abcd842323/"
INSTAGRAM = "https://www.instagram.com/goodmorningkidsrhymes/"
THREADS = "https://www.threads.com/@goodmorningkidsrhymes"
FACEBOOK_PAGE = "https://www.facebook.com/profile.php?id=61596809489559"
LINKEDIN = "https://www.linkedin.com/in/ram-mahadev-36a480318/"
REDBUBBLE = "https://www.redbubble.com/people/goodmorningkids/shop"
ROUTINE_TOOL = "https://abcd842323-spec.github.io/routine-chart-maker/"

WELCOME_TEXT = (
    "Namaste Ram! 🙏 Main tumhara personal assistant hoon.\n\n"
    "Main ye sab kar sakta hoon:\n"
    "📝 /yaad <text> — note save karo\n"
    "⏰ /remind <text> — reminder save karo\n"
    "🔗 /links — tumhare saare important links\n"
    "📊 /status — sab kaam ka current status\n"
    "📁 /files — bheji hui save files\n"
    "🎓 /skills — jo skills maine seekhi hain\n"
    "📖 /sikhao <naam> | <instructions> — mujhe nayi skill sikhao\n"
    "🌤️ /mausam <city> — live mausam\n"
    "📚 /wiki <topic> — Wikipedia summary\n"
    "🧮 /calc <expression> — hisaab karo\n"
    "🕐 /time — aaj ki date aur IST time\n"
    "🔗 /kholo — sites kholne ke buttons\n"
    "🧠 /brain — kaun se AI brains ON hain\n"
    "🖼️ /photo <prompt> — free AI image banao\n"
    "💻 /code <task> — brain se code likhwao\n"
    "🔗 /link <url> [sawal] — link do, page padh kar jawab doon\n"
    "📄 /pdf <topic> — brain se PDF banao\n"
    "📱 /app <idea> — brain se single-file HTML app banao\n"
    "🎬 /video <topic> — video ki taiyaari + experimental free video try\n"
    "🐙 /github repos — GitHub repos + latest commit\n"
    "☁️ /render status — Render services + last deploy\n"
    "🆘 /madad — poori list, ek line me har kaam\n"
    "❓ /help — saare commands\n\n"
    "Mujhse kuch bhi pooch sakte ho — pack, blog, Truelancer, Fiverr,\n"
    "Upwork, YouTube, ebook, PayPal, testing sites... Jo nahi pata\n"
    "hoga, use note karke save kar dunga — jawab ke liye Muse se\n"
    "main chat me pooch lena.\n"
    "Koi kaam sikhana ho to /sikhao se sikha do — main seekh lunga."
)

HELP_TEXT = (
    "❓ Commands:\n\n"
    "/start — welcome\n"
    "/help — ye list\n"
    "/madad — POORI list (har kaam, ek line me)\n"
    "/links — important links\n"
    "/status — sab kaam ka status\n"
    "/yaad <text> — note save karo\n"
    "/notes — notes dikhao\n"
    "/remind <text> — reminder save karo\n"
    "/reminders — reminders dikhao\n"
    "/files — save ki hui files dikhao\n"
    "/skills — seekhi hui skills ki list\n"
    "/skill <naam> — ek skill dekho\n"
    "/sikhao <naam> | <instructions> — nayi skill sikhao\n"
    "/mausam <city> — live mausam\n"
    "/wiki <topic> — Wikipedia summary\n"
    "/calc <expression> — hisaab karo\n"
    "/time — aaj ki date aur IST time\n"
    "/kholo [naam] — sites kholne ke buttons\n"
    "/brain — kaun se AI brains ON hain\n"
    "/photo <prompt> — free AI image banao\n"
    "/code <task> — brain se code likhwao\n"
    "/link <url> [sawal] — link do, page padh kar jawab/summary\n"
    "/pdf <topic> — brain se PDF banao\n"
    "/app <idea> — brain se single-file HTML app banao\n"
    "/video <topic> — video ki taiyaari + experimental free video try\n"
    "/github repos — GitHub repos + latest commit\n"
    "/render status — Render services + last deploy\n\n"
    "Photo ya document bhejo — save ho jayega.\n"
    "Koi bhi sawal likho — pehle skills, phir knowledge base, phir\n"
    "brain (agar koi key lagi hai) se jawab dunga, warna note save."
)

MADAD_TEXT = (
    "🆘 Madad — main ye sab kar sakta hun:\n\n"
    "👋 /start — welcome\n"
    "📝 /yaad <text> — note save karo\n"
    "📋 /notes — save kiye hue notes dikhao\n"
    "⏰ /remind <text> — reminder save karo\n"
    "🔔 /reminders — reminders dikhao\n"
    "📁 /files — bheji hui files dikhao (photo/document bhej kar save karo)\n"
    "🔗 /links — tumhare important links\n"
    "📊 /status — sab kaam ka current status\n"
    "🎓 /skills — seekhi hui skills ki list\n"
    "📖 /skill <naam> — ek skill dekho\n"
    "✏️ /sikhao <naam> | <instructions> — mujhe nayi skill sikhao\n"
    "🌤️ /mausam <city> — kisi bhi sheher ka live mausam (default: Sonbhadra)\n"
    "📚 /wiki <topic> — Wikipedia se chhota summary\n"
    "🧮 /calc <expression> — hisaab karo (jaise /calc 150*12)\n"
    "🕐 /time — aaj ki date aur IST time\n"
    "🔗 /kholo — sites kholne ke buttons (YouTube, Gmail, Blogger...)\n"
    "🧠 /brain — kaun se AI brains ON hain (Gemini/Groq/OpenRouter/Pollinations/DeepSeek/OpenAI/Anthropic)\n"
    "🖼️ /photo <prompt> — free AI image banao (Pollinations, koi key nahi)\n"
    "💻 /code <task> — brain se code likhwao, file bhejta hai (jaise /code python EMI calculator)\n"
    "🔗 /link <url> [sawal] — link do, page padh kar us par jawab/summary deta hai (jaise /link https://example.com ye kya hai?). Seedha link wala message bhi bhej sakte ho — bot khud padh lega.\n"
    "📄 /pdf <topic> — brain se structured PDF banao, file bhejta hai (jaise /pdf EMI kaise calculate karein). PDF Roman-script (Hinglish/English) me banta hai — Devanagari '?' ban jata hai.\n"
    "📱 /app <idea> — brain se ek single-file HTML app banao, file bhejta hai (jaise /app EMI calculator). File ko browser me kholo, app chal jayega.\n"
    "🎬 /video <topic> — video ki TAIYAARI: Manim script + voiceover + shot list, files bhejta hai. Uske baad EXPERIMENTAL free video bhi try karta hai (Hugging Face ZeroGPU — free quota sirf ~5 min/day, aksar khatam milti hai; ban gaya to video yahin bhej dunga, nahi bana to prep files hi kaam aayengi).\n"
    "🐙 /github repos — GitHub repos + latest commit (GITHUB_PAT chahiye)\n"
    "☁️ /render status — Render services + last deploy (RENDER_API_KEY chahiye)\n"
    "❓ /help — chhoti command list\n"
    "🆘 /madad — ye poori list\n\n"
    "💬 Seedha sawal bhi likh sakte ho — pehle skills, phir link (agar message\n"
    "me link hai to page padh kar jawab dunga), phir knowledge base, phir\n"
    "brain (agar koi key lagi hai) se jawab dunga.\n\n"
    "⚠️ Main ye nahi kar sakta: video RENDER karna (Render server par\n"
    "professional video nahi banta — /video pehle script + voiceover +\n"
    "shot list banata hai, phir ek EXPERIMENTAL free video try karta hai\n"
    "jo free GPU quota par chalta hai — quota khatam ho to video nahi\n"
    "banega, prep hi milegi), YouTube upload karna, PC ki files kholna,\n"
    "phone ki app khud kholna, login wali sites kholna (Facebook/Instagram\n"
    "ke login-wall links nahi padh pata). /kholo sirf link bhejta hai —\n"
    "tap karne par site browser me khulti hai. PC wala kaam karne ke liye\n"
    "PC par Claude Code chahiye."
)

LINKS_TEXT = (
    "🔗 Tumhare important links:\n\n"
    "📝 Blog: " + BLOG_HOME + "\n"
    "📦 Pack post: " + PACK_POST + "\n"
    "💼 Truelancer: " + TRUELANCER + "\n"
    "🛒 Fiverr gig: " + FIVERR_GIG + "\n"
    "💻 Upwork: " + UPWORK + "\n"
    "▶️ LittleMRhymes: " + LITTLEMRHYMES + "\n"
    "😂 Bhai_740: " + BHAI_740 + "\n"
    "📌 Pinterest: " + PINTEREST + "\n"
    "📸 Instagram: " + INSTAGRAM + "\n"
    "🧵 Threads: " + THREADS + "\n"
    "📘 Facebook Page: " + FACEBOOK_PAGE + "\n"
    "💼 LinkedIn: " + LINKEDIN + "\n"
    "🎨 Redbubble: " + REDBUBBLE + "\n"
    "🛠️ Routine Chart Maker: " + ROUTINE_TOOL
)

STATUS_TEXT = (
    "📊 Status — 10 Dec 2026 (shaam, bot ke knowledge base se):\n\n"
    "▶️ Stickman What If: Video 9 'Teleport — Only 1 Inch?' LIVE 10 Dec 07:30 IST. Videos 1–8 live. 2 videos/day (07:30 + 19:30).\n"
    "🧠 Stickman Mindset: Video 2 'Stopped Seeking Approval?' LIVE 9 Dec 19:30 IST. Video 3 (Overthinking) Ram ki haan ka wait kar raha hai — Sat 12 Dec 19:30 target.\n"
    "📝 mxo blog: free-online-tools-daily.blogspot.com — 3 posts live (Percentage, Age, EMI Calculator). Roz ek naya post 08:21 IST.\n"
    "🧮 PPF Calculator: LIVE 9 Dec — ₹1,50,000/yr × 15 yrs @7.1% = ₹40,68,209. Blog post bhi live hai.\n"
    "🎨 TeePublic: ticket MW62PL-E2442 — support ne 10 Dec 14:13 IST ko reply kiya, browser console screenshot manga hai; evidence wala reply bhej diya gaya hai. 10 Dec subah PC Chrome par retry: Publish button 5 designs par phir bhi dead — site-side fault hai.\n"
    "🏆 AI Force League: trail 100% COMPLETE 10 Dec (+6,100 points, all 15 steps). Pehla session Sat 12 Dec 11:00 IST.\n"
    "💼 Truelancer: mxo account — 10 proposals, 0 used, renewal 5 Jan 2027. Main account — 0 proposals, renewal 23 Dec 2026. Salon #667203 ka koi reply nahi.\n"
    "🏨 Hotels: 4 hotels ko 7 Dec ko WhatsApp pitch bheja — abhi tak koi reply nahi. Sirf Paradise ne 'ji sir' kaha tha, jawab de diya.\n"
    "💻 Fiverr: gig DRAFT — ID verification baki (tumhara step). Upwork: 0 Connects, IDV baki.\n"
    "📚 KDP ebook: author 'Mahesh Kumar' karke republish karna hai — tumhara step (Amazon AI agent ko allow nahi karta).\n\n"
    "Detail ke liye mujhse poocho — jaise 'truelancer', 'teepublic', 'stickman', 'league'."
)

# Brain (Gemini) ko bhejne ke liye chhota sa summary — facts, koi secret nahi.
KB_SUMMARY = (
    "10 Dec 2026 (shaam): Stickman What If Video 9 (Teleport 1 Inch) LIVE 10 Dec 07:30 IST, Videos 1-8 live. "
    "Stickman Mindset Video 2 live 9 Dec 19:30; Video 3 approval pending. "
    "mxo blog free-online-tools-daily.blogspot.com: 3 posts (Percentage, Age, EMI Calculator). "
    "PPF Calculator live 9 Dec. TeePublic ticket MW62PL-E2442: support ne 10 Dec 14:13 IST ko browser console screenshot manga hai; evidence reply bhej diya gaya hai. Publish button 5 designs par dead (site-side fault). "
    "AI Force League trail 100% COMPLETE 10 Dec (+6,100 points, all 15 steps); first session Sat 12 Dec 11:00 IST. "
    "Truelancer mxo: 10 proposals, renewal 5 Jan 2027; main: 0 proposals, renewal 23 Dec 2026. "
    "4 hotels silent since 7 Dec pitches. Fiverr gig draft (IDV pending). KDP author fix Ram-only. "
    "Ram Assistant bot: 56 skills, PWA live (ram-assistant-bot.onrender.com/app/)."
)

# --- Knowledge base: keyword -> jawab (Hinglish, chhota) ---
# Status 10 Dec 2026. Skills (skills/*.md) pehle check hoti hain,
# phir ye knowledge base, phir (agar Gemini key hai) brain.
KNOWLEDGE_BASE = [
    (["pack", "price", "kimat", "kharid", "buy", "₹149", "₹199", "149", "199", "upi"],
     "📦 Good Morning Kids Printable Pack — 20 pages, Ages 3-5, Hindi + English.\n"
     "Price: ₹199.\n"
     "UPI: 8543083014@mbk\n"
     "Blog post: " + PACK_POST),
    (["blog", "post", "blogger"],
     "📝 Blog (abcd): " + BLOG_HOME + " — 68 posts.\n"
     "🌍 Naya mxo blog: https://free-online-tools-daily.blogspot.com/ — "
     "3 posts live (Percentage, Age, EMI Calculator), roz ek naya post 08:21 IST."),
    (["truelancer", "bid", "proposal"],
     "💼 Truelancer: " + TRUELANCER + "\n"
     "Main account: ₹700/hr, 0 free proposals (renewal 23 Dec 2026). "
     "Salon #667203 ka koi reply nahi.\n"
     "mxo account: 10 proposals, 0 used, renewal 5 Jan 2027.\n"
     "Bina Ram ki haan ke bid mat lagana. French wala invite — bid mat lagana (French mandatory hai)."),
    (["fiverr", "gig"],
     "🛒 Fiverr gig: " + FIVERR_GIG + "\n"
     "$10/$25/$50. Abhi DRAFT me hai — ID verification baki hai, wo tumhe khud karna hai, phir gig dobara live hoga."),
    (["upwork"],
     "💻 Upwork: " + UPWORK + "\n"
     "$8/hr. Tax complete hai, lekin 0 Connects aur ID verification baki hai. Connects bina apply nahi kar sakte."),
    (["stickman", "what if", "teleport", "mindset"],
     "▶️ Stickman What If: Video 9 'Teleport — Only 1 Inch?' LIVE 10 Dec 07:30 IST. Videos 1–8 live. 2 videos/day.\n"
     "🧠 Stickman Mindset: Video 2 'Stopped Seeking Approval?' LIVE 9 Dec 19:30 IST. Video 3 (Overthinking) Ram ki haan ka wait kar raha hai.\n"
     "Pin BLOCKED hai dono channels par — ID verification fail (reapply 7 Jan 2027, appeal 6 Feb 2027 tak)."),
    (["littlemrhymes", "little", "mrhymes", "baby dino", "machli", "lakdi", "varnamala", "wash your hands", "haath dhoye"],
     "▶️ LittleMRhymes: " + LITTLEMRHYMES + "\n"
     "147 subs. Top video: 'The Only Song You Need for Brushing Teeth' — 1,371 views.\n"
     "'Wash Your Hands' rebuild chal raha hai — Suno song ready hai, mp3 download blocked hai; storyboard ke 7 scenes ready hain. WhatsApp wala 0:35 voice note Ram ke PC me hai."),
    (["bhai_740", "bhai 740", "comedy"],
     "😂 Bhai_740: " + BHAI_740 + "\n175 subs, 166 videos. Comedy Shorts channel — Good Morning Kids se alag rakho."),
    (["ebook", "kindle", "kdp", "book"],
     "📚 KDP ebook: sale se hata hua hai — author 'Good Morning Kids' se 'Mahesh Kumar' karke republish karna hai.\n"
     "Ye tumhe khud KDP Bookshelf se karna hai — Amazon AI agent ko allow nahi karta."),
    (["paypal"],
     "💰 PayPal: primary email maheshkumar083014@gmail.com (TeePublic payout isi par aata hai).\n"
     "Testing sites (UserTesting, Userlytics, TesterWork) sirf PayPal se payment karte hain — iska koi alternative nahi."),
    (["testing", "usertesting", "userlytics", "testerwork", "test"],
     "🧪 Testing sites:\n"
     "• Userlytics — $10 disputed hai, ticket #411645, payout email galat hai (abcd wali — PayPal wali maheshkumar083014@gmail.com honi chahiye).\n"
     "• UserTesting — practice test + PayPal setup baki hai (tumhara step).\n"
     "• TesterWork — waitlist par ho."),
    (["teepublic", "teepub"],
     "🎨 TeePublic: https://www.teepublic.com/user/goodmorningkids — 17 designs live, $0 sale.\n"
     "Ticket MW62PL-E2442: support ne 10 Dec 14:13 IST ko reply kiya — browser console screenshot manga hai; evidence wala reply bhej diya gaya hai.\n"
     "10 Dec subah PC Chrome par retry — Publish button 5 designs par phir bhi dead, koi error nahi. Site-side fault hai.\n"
     "Drafts: Panda 102966834, More Naps 102975678, Cheers to 2027 103286716, Happy December 103286993, Feed Me 103287319."),
    (["redbubble", "pod", "design"],
     "🎨 Redbubble: " + REDBUBBLE + "\n"
     "5 designs, 0 sales, $0. Store setup + PayPal verify baki hai (tumhara step)."),
    (["league", "salesforce", "ai force", "aiforce"],
     "🏆 AI Force League (Salesforce): trail 100% COMPLETE 10 Dec — +6,100 points, all 15 steps done. Pehla session Sat 12 Dec 11:00 IST (AIforce & Headless Experience Layer).\n"
     "Trailhead: https://www.salesforce.com/trailblazer/c64koo0e2srkzaftst"),
    (["ppf", "calculator"],
     "🧮 PPF Calculator: LIVE 9 Dec — https://abcd842323-spec.github.io/ppf-calculator/\n"
     "₹1,50,000/yr × 15 yrs @7.1% = ₹40,68,209. Blog post bhi live hai."),
    (["hotel", "guest house", "paradise", "om guest", "holy homestay", "mohit"],
     "🏨 Hotels: 7 Dec ko 4 hotels ko WhatsApp pitch bheja (Om Guest House, Holy Homestay, Paradise Residency, Mohit Stay Inn).\n"
     "Abhi tak koi reply nahi — sirf Paradise ne 'ji sir' kaha tha, jawab de diya. Rate: ₹7,999 one-time, floor ₹5,999."),
    (["threads"],
     "🧵 Threads: @goodmorningkidsrhymes — purana wala hi chal raha hai."),
    (["linkedin"],
     "💼 LinkedIn: " + LINKEDIN + "\n"
     "Dono accounts ID verification par atke hain — sirf Ram kar sakta hai."),
    (["amazon", "affiliate", "associates"],
     "🛒 Amazon Associates ID: goodmorning0c-21. 3 qualifying sales chahiye ~21 May 2027 tak, warna account band ho jayega.\n"
     "Amazon.in signup Ram ne band kar diya tha — dobara uski haan ke bina mat chhedo."),
    (["routine", "chart maker", "tool", "tools"],
     "🛠️ Free tools: https://abcd842323-spec.github.io/ — 41+ tools (PPF, Age, Percentage, BMI, Word Counter...).\n"
     "Routine Chart Maker: " + ROUTINE_TOOL),
    (["status", "kya haal", "haalat", "update", "kya hua"],
     STATUS_TEXT),
    (["namaste", "hi", "hello", "hey", "ram ram"],
     "Namaste Ram! 🙏 Batao, kya karna hai? /help se saare commands dekh lo, ya seedha apna sawal likh do."),
    (["shukriya", "thanks", "dhanyavad", "thank"],
     "Koi baat nahi, Ram! 😊 Aur kuch chahiye to batao."),
]


def _is_owner(update: Update) -> bool:
    user = update.effective_user
    return bool(user) and user.id == OWNER_ID


def _kb_answer(text: str):
    """Knowledge base me match dhoondho, warna None.

    Single-word keywords poore word ke roop me match hote hain
    (taaki 'hi' — 'kahin'/'nahi' ke andar — galat match na de),
    multi-word phrases aur symbols (jaise '₹199', 'bhai_740')
    substring se match hote hain.
    """
    low = text.lower()
    words = set(re.findall(r"[a-z0-9]+", low))
    for keywords, answer in KNOWLEDGE_BASE:
        for k in keywords:
            if " " in k or "_" in k or not k.isalnum():
                if k in low:
                    return answer
            elif k in words:
                return answer
    return None


def _add_note(text: str, tag: str = "note"):
    """Note save karo — Firestore me (na mile to local JSON)."""
    return store.add_note(text, tag)


def _add_reminder(text: str):
    """Reminder save karo — Firestore me (na mile to local JSON)."""
    return store.add_reminder(text)


# --- Commands ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 Links", callback_data="links"),
         InlineKeyboardButton("📊 Status", callback_data="status")],
        [InlineKeyboardButton("📝 Notes", callback_data="notes"),
         InlineKeyboardButton("🔗 Kholo", callback_data="kholo")],
        [InlineKeyboardButton("🆘 Madad", callback_data="madad")],
    ])
    await update.message.reply_text(WELCOME_TEXT, reply_markup=keyboard)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(HELP_TEXT)


async def links_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(LINKS_TEXT, disable_web_page_preview=True)


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(STATUS_TEXT)


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not _is_owner(update):
        return
    if query.data == "links":
        await query.message.reply_text(LINKS_TEXT, disable_web_page_preview=True)
    elif query.data == "status":
        await query.message.reply_text(STATUS_TEXT)
    elif query.data == "notes":
        await _send_notes(query.message)
    elif query.data == "help":
        await query.message.reply_text(HELP_TEXT)
    elif query.data == "madad":
        await query.message.reply_text(MADAD_TEXT)
    elif query.data == "kholo":
        await query.message.reply_text(
            "🔗 Kholna hai to button par tap karo — link tumhare browser me khul jayega.\n\n"
            + tools.KHOLO_NOTE,
            reply_markup=_kholo_keyboard(),
        )


async def yaad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    text = " ".join(context.args).strip()
    if not text:
        await update.message.reply_text("Likho: /yaad <note> — jaise /yaad kal subah PayPal retry karna hai")
        return
    n = _add_note(text)
    await update.message.reply_text(f"✅ Note save ho gaya (#{n}). /notes se dekh sakte ho.")


async def _send_notes(message):
    notes = store.list_notes(20)  # naye pehle
    if not notes:
        await message.reply_text("📝 Abhi koi note nahi hai. /yaad <text> se save karo.")
        return
    lines = ["📝 Notes (naye pehle):"]
    for i, note in enumerate(notes, 1):
        tag = f"[{note.get('tag', 'note')}] " if note.get("tag") not in (None, "note") else ""
        lines.append(f"{i}. {tag}{note.get('text', '')} ({note.get('time', '')})")
    await message.reply_text("\n".join(lines))


async def notes_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await _send_notes(update.message)


async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    text = " ".join(context.args).strip()
    if not text:
        await update.message.reply_text("Likho: /remind <text> — jaise /remind shaam 7 baje Posts 16-17 check karna")
        return
    n = _add_reminder(text)
    await update.message.reply_text(
        f"⏰ Reminder save ho gaya (#{n}).\n"
        "Note: ye bot abhi sirf reminder save karta hai — waqt par khud yaad nahi dilata, "
        "/reminders se list dekh lena."
    )


async def reminders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    rems = store.list_reminders(20)  # naye pehle
    if not rems:
        await update.message.reply_text("⏰ Abhi koi reminder nahi hai. /remind <text> se save karo.")
        return
    lines = ["⏰ Reminders:"]
    for i, r in enumerate(rems, 1):
        mark = "✅" if r.get("done") else "🔔"
        lines.append(f"{i}. {mark} {r.get('text', '')} ({r.get('time', '')})")
    await update.message.reply_text("\n".join(lines))


async def files_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    names = store.list_files(30)
    if not names:
        await update.message.reply_text("📁 Abhi koi file save nahi hai. Photo ya document bhejo — save ho jayega.")
        return
    lines = ["📁 Save ki hui files:"]
    for i, name in enumerate(names, 1):
        lines.append(f"{i}. {name}")
    lines.append("\nFile wapas chahiye to Muse ko naam batao.")
    await update.message.reply_text("\n".join(lines))


# --- Built-in tools: /mausam, /wiki, /calc, /time, /kholo, /madad ---

def _kholo_keyboard():
    """Kholo links ka inline keyboard — 2 buttons per row."""
    rows = []
    links = tools.KHOLO_LINKS
    for i in range(0, len(links), 2):
        row = [InlineKeyboardButton(name, url=url) for name, url in links[i:i + 2]]
        rows.append(row)
    return InlineKeyboardMarkup(rows)


async def mausam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    city = " ".join(context.args).strip() or "Sonbhadra"
    await update.message.reply_text(tools.weather_text(city), disable_web_page_preview=True)


async def wiki(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    topic = " ".join(context.args).strip()
    if not topic:
        await update.message.reply_text("Likho: /wiki <topic> — jaise /wiki Taj Mahal")
        return
    await update.message.reply_text(tools.wiki_text(topic), disable_web_page_preview=True)


async def calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    expr = " ".join(context.args).strip()
    await update.message.reply_text(tools.calc_text(expr))


async def time_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(tools.ist_time_text())


async def kholo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sites kholne ke buttons/links. IMPORTANT: bot phone ki app khud nahi
    khol sakta — sirf link bhejta hai, tap karne par browser me khulti hai."""
    if not _is_owner(update):
        return
    name = " ".join(context.args).strip()
    if name:
        found = tools.find_kholo_link(name)
        if found:
            link_name, url = found
            await update.message.reply_text(
                f"🔗 {link_name}:\n{url}\n\n"
                "👆 Link par tap karo — tumhare browser me khul jayega.\n\n"
                + tools.KHOLO_NOTE,
                disable_web_page_preview=True,
            )
        else:
            await update.message.reply_text(
                f"❌ '{name}' ka link nahi mila. /kholo se saari links dekho."
            )
        return
    await update.message.reply_text(
        "🔗 Kholna hai to button par tap karo — link tumhare browser me khul jayega.\n\n"
        + tools.KHOLO_NOTE,
        reply_markup=_kholo_keyboard(),
    )


async def madad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(MADAD_TEXT)


# --- v2: /brain, /photo, /code, /video, /github, /render ---

_BRAIN_INFO = (
    "Gemini — FREE key (aistudio.google.com), pehle se live hai.\n"
    "Groq — FREE key (console.groq.com, no card): 30 req/min, 1,000/day.\n"
    "OpenRouter — FREE key (openrouter.ai/keys, no card): :free models, "
    "20 req/min, 50/day.\n"
    "Pollinations text — koi key nahi: 1 req/45 sec, 100/day, best-effort.\n"
    "DeepSeek / OpenAI / Anthropic — PAID keys hain. Key kharidna ya "
    "nahi, ye sirf tumhara faisla hai — bot khud kabhi account ya "
    "key nahi banata, aur bina key ke bhi poora kaam karta hai.\n"
    "Hugging Face Inference API ko brain ke roop me wire NAHI kiya — "
    "uske free credits Oct/Nov 2026 se band hain."
)


def brain_status_text():
    """Kaun se brains ON hain — /brain aur web chat dono ke liye."""
    lines = ["🧠 Brain status:"]
    for name, model, on, note in brain_mod.brain_status_list():
        mark = "✅ ON" if on else "⚪ OFF (key nahi lagi)"
        lines.append(f"• {name} ({model}) — {mark} — {note}")
    active = brain_mod.active_brains()
    if active:
        order = " → ".join(n for n, _ in active)
        lines.append(
            "\nOrder: " + order
            + " → Pollinations (free fallback, bina key ke) "
            "(pehla working brain jeetta hai)."
        )
    else:
        lines.append(
            "\n⚠️ Koi keyed brain ON nahi hai — Pollinations (bina key ka "
            "free fallback) se chhote jawab milenge. Gemini free key lagao "
            "to brain poora ON ho jayega."
        )
    lines.append("\n" + _BRAIN_INFO)
    return "\n".join(lines)


async def brain_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(brain_status_text())


async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Free AI image — Pollinations (koi key nahi)."""
    if not _is_owner(update):
        return
    prompt = " ".join(context.args).strip()
    if not prompt:
        await update.message.reply_text(
            "Likho: /photo <prompt> — jaise /photo cute panda with new year hat"
        )
        return
    if len(prompt) > 300:
        prompt = prompt[:300]
    try:
        result = tools.fetch_pollinations_image(prompt)
    except Exception:
        await update.message.reply_text(
            "🖼️ Photo nahi ban payi (network problem ya Pollinations down hai). "
            "Thodi der baad /photo dobara try karo."
        )
        return
    if not result:
        await update.message.reply_text(
            "🖼️ Photo nahi ban payi — Pollinations se image nahi mili. "
            "Prompt badal kar dobara try karo."
        )
        return
    data, _content_type = result
    try:
        await update.message.reply_photo(
            photo=io.BytesIO(data),
            caption="🖼️ " + prompt + "\n\nFree AI image (Pollinations).",
        )
    except Exception:
        await update.message.reply_text(
            "🖼️ Photo ban gayi thi, par Telegram ko bhejte waqt gadbad ho gayi. "
            "Dobara try karo."
        )


_CODE_LANGS = {
    "python": ("py", "Python"),
    "py": ("py", "Python"),
    "javascript": ("js", "JavaScript"),
    "js": ("js", "JavaScript"),
    "typescript": ("ts", "TypeScript"),
    "ts": ("ts", "TypeScript"),
    "html": ("html", "HTML"),
    "css": ("css", "CSS"),
    "bash": ("sh", "Bash"),
    "shell": ("sh", "Bash"),
    "sh": ("sh", "Bash"),
    "java": ("java", "Java"),
    "c": ("c", "C"),
    "cpp": ("cpp", "C++"),
    "c++": ("cpp", "C++"),
    "go": ("go", "Go"),
    "rust": ("rs", "Rust"),
    "php": ("php", "PHP"),
    "sql": ("sql", "SQL"),
    "ruby": ("rb", "Ruby"),
    "kotlin": ("kt", "Kotlin"),
}

_CODE_MAX_LINES = 300


def _slug(text, fallback="code"):
    slug = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    return (slug or fallback)[:30]


def _extract_fenced_code(text):
    """Pehla fenced code block nikalo — (code, baaki_text) ya (None, text)."""
    m = re.search(r"```(?:[a-zA-Z0-9_+-]*)?\n(.*?)```", text, re.S)
    if m:
        return m.group(1).strip(), (text[: m.start()] + text[m.end():]).strip()
    return None, text


def _unique_path(filename):
    path = os.path.join(FILES_DIR, filename)
    if not os.path.exists(path):
        return path
    stem, ext = os.path.splitext(filename)
    i = 2
    while os.path.exists(os.path.join(FILES_DIR, f"{stem}_{i}{ext}")):
        i += 1
    return os.path.join(FILES_DIR, f"{stem}_{i}{ext}")


async def code_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Brain se code likhwao — file bhejta hai + 2 line explanation."""
    if not _is_owner(update):
        return
    raw = " ".join(context.args).strip()
    if not raw:
        await update.message.reply_text(
            "Likho: /code <task> — jaise /code EMI calculator banao\n"
            "Language bhi de sakte ho: /code python EMI calculator banao"
        )
        return
    words = raw.split(None, 1)
    lang_key = words[0].lower() if words else ""
    if lang_key in _CODE_LANGS and len(words) > 1:
        ext, lang_name = _CODE_LANGS[lang_key]
        task = words[1]
    else:
        ext, lang_name = "py", "Python"
        task = raw
    if not brain_mod.has_any_brain():
        await update.message.reply_text(
            "💻 Code likhne ke liye brain chahiye — abhi koi brain ON nahi hai.\n"
            "Gemini free key lagao (AI Studio se, free hai), phir /code try karo."
        )
        return
    prompt = (
        "Write complete working " + lang_name + " code for this task: " + task
        + ". Return the code in ONE fenced code block, then a 2-line "
        "Hinglish explanation after the block. No extra talk. "
        "Keep the code under 300 lines, complete and runnable."
    )
    answer = brain_mod.answer_raw(prompt)
    if not answer:
        await update.message.reply_text(
            "💻 Brain se code nahi mil paya (network ya quota problem). "
            "Thodi der baad dobara try karo."
        )
        return
    code, rest = _extract_fenced_code(answer)
    if not code:
        await update.message.reply_text(
            "💻 Brain ne code wapas nahi diya — task ko aur saaf likh kar "
            "dobara try karo (jaise /code python EMI calculator banao)."
        )
        return
    lines = code.split("\n")
    if len(lines) > _CODE_MAX_LINES:
        code = "\n".join(lines[:_CODE_MAX_LINES])
        truncated = True
    else:
        truncated = False
    filename = "code_" + _slug(task) + "." + ext
    path = _unique_path(filename)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(code + "\n")
        store.record_file(os.path.basename(path), os.path.getsize(path) // 1024, "")
    except Exception:
        await update.message.reply_text(
            "💻 Code ban gaya tha, par file save nahi ho payi. Dobara try karo."
        )
        return
    expl_lines = [l.strip() for l in rest.split("\n") if l.strip()][:2]
    if expl_lines:
        explanation = "\n".join(expl_lines)
    else:
        explanation = (
            "Ye code '" + task + "' karta hai — " + lang_name + " me likha hai."
        )
    if truncated:
        explanation += "\n⚠️ Code 300 lines se zyada tha, isliye pehli 300 lines bheji hain."
    caption = "💻 " + explanation
    try:
        with open(path, "rb") as f:
            await update.message.reply_document(
                document=f, filename=os.path.basename(path), caption=caption
            )
    except Exception:
        await update.message.reply_text(
            "💻 Code file ban gayi thi, par Telegram ko bhejte waqt gadbad ho gayi. "
            "Dobara try karo."
        )


async def _answer_about_link(update, url, question):
    """Link fetch karke brain se jawab do. Success par True,
    fetch/brain fail par False (caller normal flow par wapas jaye)."""
    try:
        title, text = tools.fetch_url_text(url)
    except ValueError as e:
        await update.message.reply_text("🔗 " + str(e))
        return True
    except Exception:
        await update.message.reply_text(
            "🔗 Link khul nahi paya (network problem). Dobara try karo."
        )
        return True
    prompt = tools.link_answer_prompt(url, title, text, question)
    answer = brain_mod.answer_raw(prompt)
    if not answer:
        return False
    shown_title = title or url
    await update.message.reply_text(
        "🔗 " + shown_title + "\n\n" + answer,
        disable_web_page_preview=True,
    )
    return True


async def link_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ /link <url> [sawal] — page padh kar brain se jawab do."""
    if not _is_owner(update):
        return
    args = " ".join(context.args).strip()
    if not args:
        await update.message.reply_text(
            "Likho: /link <url> [sawal] — jaise /link https://example.com ye kya hai?\n"
            "Seedha link wala message bhi bhej sakte ho, bot khud padh lega."
        )
        return
    urls = tools.extract_urls(args)
    if not urls:
        await update.message.reply_text(
            "🔗 Isme koi link nahi mila — http:// ya https:// wala link do."
        )
        return
    url = urls[0]
    question = args.replace(url, "", 1).strip()
    handled = await _answer_about_link(update, url, question or None)
    if not handled:
        await update.message.reply_text(
            "🔗 Page padh liya, par brain se jawab nahi mil paya "
            "(network ya quota problem). Thodi der baad dobara try karo."
        )


async def pdf_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ /pdf <topic> — brain se structured content likhwao, real PDF bhejta hai.
    PDF Roman-script (Hinglish/English) me banta hai — fpdf2 core fonts
    sirf latin-1 hain, Devanagari '?' ban jata hai."""
    if not _is_owner(update):
        return
    topic = " ".join(context.args).strip()
    if not topic:
        await update.message.reply_text(
            "Likho: /pdf <topic> — jaise /pdf EMI kaise calculate karein"
        )
        return
    if not brain_mod.has_any_brain():
        await update.message.reply_text(
            "📄 PDF banane ke liye brain chahiye — abhi koi brain ON nahi hai.\n"
            "Gemini free key lagao (AI Studio se, free hai), phir /pdf try karo."
        )
        return
    prompt = (
        "Write a structured document in ROMAN script only (Hinglish/English, "
        "NO Devanagari characters) about: " + topic + ". Use EXACTLY this format:\n\n"
        "# <Title>\n"
        "## <Heading 1>\n"
        "- bullet point (short, one line)\n"
        "- bullet point\n"
        "## <Heading 2>\n"
        "- bullet point\n"
        "- bullet point\n\n"
        "3-5 headings, 3-6 bullets each, short lines. No extra talk outside this format."
    )
    answer = brain_mod.answer_raw(prompt)
    if not answer:
        await update.message.reply_text(
            "📄 Brain se PDF content nahi mil paya (network ya quota problem). "
            "Thodi der baad dobara try karo."
        )
        return
    title, sections = pdfgen.parse_structured(answer)
    if not sections:
        await update.message.reply_text(
            "📄 Brain ne structured content nahi diya — topic ko aur saaf likh kar "
            "dobara try karo."
        )
        return
    try:
        data = pdfgen.build_pdf_bytes(title or topic, sections)
    except Exception:
        await update.message.reply_text(
            "📄 PDF banate waqt gadbad ho gayi. Dobara try karo."
        )
        return
    filename = "pdf_" + _slug(topic, "document") + ".pdf"
    path = _unique_path(filename)
    try:
        with open(path, "wb") as f:
            f.write(data)
        store.record_file(os.path.basename(path), os.path.getsize(path) // 1024, "")
        with open(path, "rb") as f:
            await update.message.reply_document(
                document=f,
                filename=os.path.basename(path),
                caption=(
                    "📄 " + (title or topic)
                    + "\n\nYe PDF hai — kholo aur padho. Roman-script me hai."
                ),
            )
    except Exception:
        await update.message.reply_text(
            "📄 PDF ban gaya tha, par Telegram ko bhejte waqt gadbad ho gayi. "
            "Dobara try karo."
        )


_APP_MAX_LINES = 400


async def app_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ /app <idea> — brain se ONE single-file HTML app likhwao, file bhejta hai.
    File ko browser me kholo — app chal jayega (inline CSS+JS)."""
    if not _is_owner(update):
        return
    idea = " ".join(context.args).strip()
    if not idea:
        await update.message.reply_text(
            "Likho: /app <idea> — jaise /app EMI calculator banao"
        )
        return
    if not brain_mod.has_any_brain():
        await update.message.reply_text(
            "📱 App banane ke liye brain chahiye — abhi koi brain ON nahi hai.\n"
            "Gemini free key lagao (AI Studio se, free hai), phir /app try karo."
        )
        return
    prompt = (
        "Write ONE complete single-file HTML app for: " + idea + ". "
        "Inline CSS in <style> and JS in <script>, mobile-friendly, "
        "works by opening the file in a browser (no external files, "
        "no external images). Return ONLY ONE fenced ```html block, "
        "no extra text outside the block. Max 400 lines."
    )
    answer = brain_mod.answer_raw(prompt)
    if not answer:
        await update.message.reply_text(
            "📱 Brain se app nahi mil paya (network ya quota problem). "
            "Thodi der baad dobara try karo."
        )
        return
    code, _rest = _extract_fenced_code(answer)
    if not code:
        # Brain ne fence nahi diya — poora jawab HTML lagta ho to le lo.
        if "<html" in answer.lower() or "<!doctype" in answer.lower():
            code = answer.strip()
        else:
            await update.message.reply_text(
                "📱 Brain ne HTML app nahi diya — idea ko aur saaf likh kar "
                "dobara try karo (jaise /app EMI calculator banao)."
            )
            return
    lines = code.split("\n")
    truncated = False
    if len(lines) > _APP_MAX_LINES:
        code = "\n".join(lines[:_APP_MAX_LINES])
        truncated = True
    filename = "app_" + _slug(idea, "app") + ".html"
    path = _unique_path(filename)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(code + "\n")
        store.record_file(os.path.basename(path), os.path.getsize(path) // 1024, "")
        note = (
            "📱 App ready — '" + idea + "'\n"
            "File ko browser me kholo, app chal jayega.\n"
            "Ye ek single-file HTML app hai (CSS+JS andar hi hai)."
        )
        if truncated:
            note += "\n⚠️ App 400 lines se zyada tha, isliye pehli 400 lines bheji hain."
        with open(path, "rb") as f:
            await update.message.reply_document(
                document=f, filename=os.path.basename(path), caption=note
            )
    except Exception:
        await update.message.reply_text(
            "📱 App ban gaya tha, par file bhejte waqt gadbad ho gayi. "
            "Dobara try karo."
        )


def _extract_video_sections(answer):
    """Brain ke jawab se (manim_code, voiceover, shots) nikalo.
    Parse fail ho to (None, None, None)."""
    code, rest = _extract_fenced_code(answer)
    if not code:
        return None, None, None
    voiceover = ""
    shots = ""
    m_vo = re.search(r"VOICEOVER:\s*(.*?)(?=\nSHOTS:|\Z)", rest, re.S | re.I)
    if m_vo:
        voiceover = m_vo.group(1).strip()
    m_sh = re.search(r"SHOTS:\s*(.*)", rest, re.S | re.I)
    if m_sh:
        shots = m_sh.group(1).strip()
    return code, voiceover, shots


def _send_thread_message(bot_token, chat_id, text):
    """Background thread se Ram ko ek message bhejo (apna Bot instance)."""
    try:
        from telegram import Bot

        bot = Bot(token=bot_token)
        asyncio.run(bot.send_message(chat_id=chat_id, text=text))
    except Exception:
        pass


def _video_gen_worker(bot_token, chat_id, topic):
    """Background thread: EXPERIMENTAL free video (HF ZeroGPU) try karo.
    Ban gaya to video bhej do; fail ho to honest reason bhej do.
    Prep files pehle se bheji ja chuki hoti hain — ye sirf bonus try hai."""
    prompt = topic + " — cinematic short clip"
    try:
        data, filename = video_gen.generate_video(prompt)
    except video_gen.VideoGenError as e:
        _send_thread_message(bot_token, chat_id, e.reason)
        return
    except Exception:
        _send_thread_message(
            bot_token,
            chat_id,
            "🎬 Free video try kiya, par kuch gadbad ho gayi — "
            "prep files upar hain, unse video baad me ban jayega.",
        )
        return
    try:
        from telegram import Bot

        bot = Bot(token=bot_token)
        asyncio.run(
            bot.send_video(
                chat_id=chat_id,
                video=io.BytesIO(data),
                filename=filename,
                caption=(
                    "🎬 Free video ban gaya — '" + topic + "'\n\n"
                    "Experimental free AI video (Hugging Face ZeroGPU, "
                    "1-sec clip). Poora video abhi bhi PC par Manim se "
                    "banta hai — prep files upar hain."
                ),
            )
        )
    except Exception:
        _send_thread_message(
            bot_token,
            chat_id,
            "🎬 Video ban gaya tha, par Telegram ko bhejte waqt gadbad ho gayi.",
        )


def _start_video_gen_thread(update, topic):
    """Free video attempt ko background thread me chalao — bot turant
    reply de deta hai, video taiyaar hote hi aata hai. Chat ID na mile
    (jaise tests me) to chupchaap skip — prep pehle se bhej di hoti hai."""
    chat = getattr(update, "effective_chat", None)
    chat_id = getattr(chat, "id", None) if chat else None
    if not chat_id or not BOT_TOKEN:
        return
    t = threading.Thread(
        target=_video_gen_worker, args=(BOT_TOKEN, chat_id, topic), daemon=True
    )
    t.start()


async def video_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Video PREP skill — Manim script + voiceover + shot list banata hai,
    phir EXPERIMENTAL free video (HF ZeroGPU) background me try karta hai.
    HONEST LIMIT: Render par video render NAHI hota. Prep hi pakki hai;
    free video free GPU quota par chalta hai — quota khatam ho to nahi
    banega. Poora render PC par Claude Code + Manim se hota hai."""
    if not _is_owner(update):
        return
    topic = " ".join(context.args).strip()
    if not topic:
        await update.message.reply_text(
            "Likho: /video <topic> — jaise /video what if gravity stopped for 5 seconds\n"
            "Bot script + voiceover + shot list banakar files bhejega."
        )
        return
    if not brain_mod.has_any_brain():
        # Brain OFF hai to prep nahi ban sakti — seedha free video try karo.
        await update.message.reply_text(
            "🎬 Brain OFF hai, isliye script/voiceover prep nahi ban payi — "
            "seedha EXPERIMENTAL free video try kar raha hun (Hugging Face "
            "ZeroGPU). Ban gaya to yahin bhej dunga (2-10 min lag sakte hain), "
            "quota khatam hui to bata dunga."
        )
        _start_video_gen_thread(update, topic)
        return
    prompt = (
        "Prepare a 30-60 second vertical 9:16 educational video about: "
        + topic
        + ". Reply in EXACTLY this format:\n\n"
        "```python\n"
        "<complete Manim Community Edition scene script, class X(Scene), "
        "1080x1920 vertical, dark background, simple shapes and text>\n"
        "```\n"
        "VOICEOVER:\n"
        "<English voiceover script, 60-90 words, hook first>\n"
        "SHOTS:\n"
        "<numbered shot list, one line per shot: time + visual + voiceover line>\n\n"
        "No extra talk outside this format."
    )
    answer = brain_mod.answer_raw(prompt)
    if not answer:
        await update.message.reply_text(
            "🎬 Brain se video prep nahi mil paya (network ya quota problem). "
            "Thodi der baad dobara try karo."
        )
        return
    slug = _slug(topic, "video")
    code, voiceover, shots = _extract_video_sections(answer)
    if not code:
        # Parse fail — poora jawab ek file me bhej do.
        path = _unique_path("video_" + slug + ".md")
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(answer)
            store.record_file(os.path.basename(path), os.path.getsize(path) // 1024, "")
            with open(path, "rb") as f:
                await update.message.reply_document(
                    document=f,
                    filename=os.path.basename(path),
                    caption=(
                        "🎬 Video prep — '" + topic + "'\n"
                        "Format thoda alag aaya, isliye poora jawab ek file me hai.\n\n"
                        "🎬 EXPERIMENTAL free video bhi try ho raha hai — "
                        "ban gaya to yahin bhej dunga.\n\n"
                        + _VIDEO_LIMIT_NOTE
                    ),
                )
            _start_video_gen_thread(update, topic)
        except Exception:
            await update.message.reply_text(
                "🎬 Video prep ban gaya tha, par file bhejte waqt gadbad ho gayi. "
                "Dobara try karo."
            )
        return
    scene = "Scene"
    m_scene = re.search(r"class\s+(\w+)\s*\(\s*Scene\s*\)", code)
    if m_scene:
        scene = m_scene.group(1)
    files = []
    try:
        p_code = _unique_path("video_" + slug + "_manim.py")
        with open(p_code, "w", encoding="utf-8") as f:
            f.write(code + "\n")
        store.record_file(os.path.basename(p_code), os.path.getsize(p_code) // 1024, "")
        files.append(p_code)
        if voiceover:
            p_vo = _unique_path("video_" + slug + "_voiceover.txt")
            with open(p_vo, "w", encoding="utf-8") as f:
                f.write(voiceover + "\n")
            store.record_file(os.path.basename(p_vo), os.path.getsize(p_vo) // 1024, "")
            files.append(p_vo)
        if shots:
            p_sh = _unique_path("video_" + slug + "_shots.txt")
            with open(p_sh, "w", encoding="utf-8") as f:
                f.write(shots + "\n")
            store.record_file(os.path.basename(p_sh), os.path.getsize(p_sh) // 1024, "")
            files.append(p_sh)
    except Exception:
        await update.message.reply_text(
            "🎬 Video prep ban gaya tha, par files save nahi ho payi. Dobara try karo."
        )
        return
    names = ", ".join(os.path.basename(p) for p in files)
    caption = (
        "🎬 Video prep ready — '" + topic + "'\n"
        "Files: " + names + "\n\n"
        "🎬 EXPERIMENTAL free video bhi try ho raha hai (Hugging Face "
        "ZeroGPU) — ban gaya to yahin bhej dunga (2-10 min), nahi bana "
        "to bata dunga.\n\n"
        "⚠️ Ye RENDER nahi hai — sirf taiyaari hai (script + voiceover + shot list).\n\n"
        "PC par render karne ke liye:\n"
        "1) Ye files PC par ek folder me download karo.\n"
        "2) Us folder me Claude Code kholo aur ye command chalao:\n"
        "manim render -qm --format=mp4 -r 1080,1920 "
        + os.path.basename(p_code) + " " + scene + "\n\n"
        + _VIDEO_LIMIT_NOTE
    )
    try:
        for p in files:
            with open(p, "rb") as f:
                await update.message.reply_document(
                    document=f, filename=os.path.basename(p)
                )
        await update.message.reply_text(caption)
        _start_video_gen_thread(update, topic)
    except Exception:
        await update.message.reply_text(
            "🎬 Files ban gayi thi, par Telegram ko bhejte waqt gadbad ho gayi. "
            "Dobara try karo."
        )


_VIDEO_LIMIT_NOTE = (
    "Sachchai: Render (free server) par professional video render nahi hota — "
    "na Manim, na FFmpeg render. Bot sirf script, voiceover aur shot list "
    "bana sakta hai. Asli render tumhare PC par Claude Code + Manim se hota hai."
)


async def github_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    sub = " ".join(context.args).strip().lower()
    if sub in ("repos", "repo", "list"):
        await update.message.reply_text(
            integrations.github_repos_text(), disable_web_page_preview=True
        )
        return
    await update.message.reply_text(
        "Likho: /github repos — tumhare GitHub repos + latest commit.\n"
        "(GITHUB_PAT key lagi ho to hi chalega — nahi lagi to /github repos "
        "me hi enable karne ke steps mil jayenge.)"
    )


async def render_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    sub = " ".join(context.args).strip().lower()
    if sub in ("status", "services", "list"):
        await update.message.reply_text(
            integrations.render_services_text(), disable_web_page_preview=True
        )
        return
    await update.message.reply_text(
        "Likho: /render status — Render services + last deploy.\n"
        "(RENDER_API_KEY lagi ho to hi chalega — nahi lagi to /render status "
        "me hi enable karne ke steps mil jayenge.)"
    )


# --- Skills: /skills, /skill, /sikhao ---

async def skills_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text(skillkit.format_skill_list(skillkit.load_skills()))


async def skill_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    name = " ".join(context.args).strip()
    if not name:
        await update.message.reply_text(
            "Likho: /skill <naam> — jaise /skill youtube-upload-checklist.\n/skills se list dekho."
        )
        return
    sk = skillkit.find_skill(name, skillkit.load_skills())
    if not sk:
        await update.message.reply_text(
            f"❌ Skill '{name}' nahi mili. /skills se list dekho."
        )
        return
    await update.message.reply_text(skillkit.format_skill(sk))


async def sikhao(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ram nayi skill sikhata hai. Do tareeke:
    1. Ek message me: /sikhao <naam> | <instructions>
    2. Do message me: /sikhao <naam> bhejo, phir instructions alag message me.
    Skill turant live ho jati hai — restart nahi chahiye."""
    if not _is_owner(update):
        return
    raw = (update.message.text or "")
    rest = raw[len("/sikhao"):].strip()
    if "|" in rest:
        name, instructions = rest.split("|", 1)
        name, instructions = name.strip(), instructions.strip()
        if not name or not instructions:
            await update.message.reply_text(
                "Format: /sikhao <naam> | <instructions>\n"
                "Jaise: /sikhao hashtag | Har video ke liye 5 hashtags do, English me, # se shuru."
            )
            return
        slug, _ = skillkit.teach_skill(name, instructions)
        await update.message.reply_text(
            f"✅ Skill seekh li: {slug}\n"
            "Ab isse related sawal par main ye skill use karunga. /skills se list dekho."
        )
        return
    if rest:
        context.user_data["pending_skill"] = rest
        await update.message.reply_text(
            f"📝 Skill '{rest}' — ab uske instructions bhejo "
            "(ek message me likh do, jaise: 'jab Ram poochhe to...')."
        )
        return
    await update.message.reply_text(
        "Likho: /sikhao <naam> | <instructions>\n"
        "Ya: /sikhao <naam> bhejo, phir instructions alag message me."
    )


async def on_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ram ne document bheja — data/files/ me save karo."""
    if not _is_owner(update):
        return
    doc = update.message.document
    if not doc:
        return
    name = doc.file_name or f"file_{doc.file_unique_id}"
    # Naam me kharab characters hatado, overwrite se bacho
    safe = "".join(c if c.isalnum() or c in "._- " else "_" for c in name).strip() or "file"
    path = os.path.join(FILES_DIR, safe)
    if os.path.exists(path):
        stem, ext = os.path.splitext(safe)
        path = os.path.join(FILES_DIR, f"{stem}_{doc.file_unique_id}{ext}")
        safe = os.path.basename(path)
    try:
        tg_file = await context.bot.get_file(doc.file_id)
        await tg_file.download_to_drive(path)
        size_kb = os.path.getsize(path) // 1024
        store.record_file(safe, size_kb, doc.file_id)
        await update.message.reply_text(
            f"✅ File save ho gayi: {safe} ({size_kb} KB)\n/files se list dekh sakte ho."
        )
    except Exception as e:
        await update.message.reply_text(f"❌ File save nahi ho payi: {e}")


async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ram ne photo bheji — data/files/ me save karo."""
    if not _is_owner(update):
        return
    photo = update.message.photo[-1]
    name = f"photo_{photo.file_unique_id}.jpg"
    path = os.path.join(FILES_DIR, name)
    try:
        tg_file = await context.bot.get_file(photo.file_id)
        await tg_file.download_to_drive(path)
        size_kb = os.path.getsize(path) // 1024
        store.record_file(name, size_kb, photo.file_id)
        await update.message.reply_text(f"✅ Photo save ho gayi: {name} ({size_kb} KB)\n/files se list dekh sakte ho.")
    except Exception as e:
        await update.message.reply_text(f"❌ Photo save nahi ho payi: {e}")


# --- v4.6: free-text intent routing ---
# Ram ki shikayat (10 Dec): "bot bas faltu kam kar raha hai" — free text
# jaise "aaj mausam kaisa hai" / "12*8" seedha brain ko ja raha tha, jabki
# bot ke paas inke liye built-in tools (tools.py) pehle se hain. Ab on_text
# brain se PEHLE ye intent check karta hai. Sab patterns conservative hain:
# unsure ho to None wapas karo aur brain/KB flow jaise chalta tha waise chale.

_TIME_RE = re.compile(
    r"\b(kitne baje|time kya|kya time hai|samay kya|aaj ki date|aaj ka time|"
    r"date kya|time batao|kitna time hua|abhi kitne baje|time kya hua)\b",
    re.I,
)
_WEATHER_CITY_BEFORE_RE = re.compile(r"^(.+?)\s+ka\s+(?:mausam|weather)\b", re.I)
_WEATHER_CITY_IN_RE = re.compile(
    r"^(?:mausam|weather)\b.*?\b(?:in|me|mein)\s+([A-Za-z][A-Za-z ]+?)\s*$", re.I
)
_WEATHER_ASK_RE = re.compile(
    r"\b(mausam|weather)\s+(kaisa|kya)\b|\b(aaj|kal)\s+(ka\s+)?(mausam|weather)\b",
    re.I,
)
_WIKI_LEAD_RE = re.compile(r"^(?:wiki|wikipedia)\s+(.+)$", re.I)
_WIKI_ABOUT_RE = re.compile(
    r"^(.+?)\s+(?:ke baare me|ke bare me|about)\s+(?:wiki|wikipedia)$", re.I
)
_WIKI_TAIL_RE = re.compile(r"^(.+?)\s+(?:wiki|wikipedia)$", re.I)
_KHOLO_LEAD_RE = re.compile(r"^(?:kholo|khol|open)\s+(.+)$", re.I)
_KHOLO_TAIL_RE = re.compile(r"^(.+?)\s+(?:kholo|khol|open)$", re.I)
_CITY_FILLERS = {
    "aaj", "kal", "wahan", "yahan", "batao", "bata", "kaisa", "kya",
    "hai", "hoga", "hogi", "ka", "ki", "ke",
}
_CALC_CHARS_RE = re.compile(r"^[0-9+\-*/%().,\s]+$")
_CALC_DATE_RE = re.compile(r"\d{1,2}\s*[-/]\s*\d{1,2}\s*[-/]\s*\d{2,4}")


def _clean_city(raw):
    """City naam se filler words hatao ('aaj delhi' -> 'delhi')."""
    words = [
        w for w in re.split(r"\s+", (raw or "").strip())
        if w.lower() not in _CITY_FILLERS
    ]
    return " ".join(words).strip(" .,?!") or None


def _extract_weather_city(text):
    """'delhi ka mausam' / 'mausam kaisa hai delhi me' se city nikalo,
    warna None (default city use hogi)."""
    m = _WEATHER_CITY_BEFORE_RE.match(text)
    if m:
        city = _clean_city(m.group(1))
        if city:
            return city
    m = _WEATHER_CITY_IN_RE.match(text)
    if m:
        city = _clean_city(m.group(1))
        if city:
            return city
    return None


def _route_builtin_intent(text):
    """Free text ko built-in tool se jawab do, ya None (unsure ho to
    brain/KB flow par chhod do). Kabhi exception nahi deta."""
    try:
        low = (text or "").lower()
        # 1. Time / date — "kitne baje hain", "aaj ki date".
        if _TIME_RE.search(low):
            return tools.ist_time_text()
        # 2. Mausam — sirf saaf sawal par ("delhi ka mausam", "aaj mausam
        # kaisa hai"). "mausam par kavita likho" jaise text yahan nahi aate.
        if (
            _WEATHER_CITY_BEFORE_RE.match(text)
            or _WEATHER_CITY_IN_RE.match(text)
            or _WEATHER_ASK_RE.search(low)
            or low.strip() in ("mausam", "weather")
        ):
            return tools.weather_text(_extract_weather_city(text) or "Sonbhadra")
        # 3. Wiki — "wiki taj mahal", "taj mahal wiki", "taj mahal ke baare me wiki".
        m = (
            _WIKI_LEAD_RE.match(text)
            or _WIKI_ABOUT_RE.match(text)
            or _WIKI_TAIL_RE.match(text)
        )
        if m:
            topic = m.group(1).strip(" .?!")
            if topic:
                return tools.wiki_text(topic)
        # 4. Kholo — "youtube kholo", "kholo gmail" (sirf known link ho to).
        m = _KHOLO_LEAD_RE.match(text) or _KHOLO_TAIL_RE.match(text)
        if m:
            found = tools.find_kholo_link(m.group(1).strip())
            if found:
                link_name, url = found
                return (
                    f"🔗 {link_name}:\n{url}\n\n"
                    "👆 Link par tap karo — tumhare browser me khul jayega.\n\n"
                    + tools.KHOLO_NOTE
                )
        # 5. Calc — sirf saaf math expression ("12*8", "150*12", "100 + 50").
        # Date jaisi cheez ("10-12-2026", "12-8") yahan nahi aati.
        expr = (text or "").strip().rstrip("=?").strip()
        if (
            _CALC_CHARS_RE.match(expr)
            and re.search(r"\d", expr)
            and not _CALC_DATE_RE.search(expr)
            and (
                any(op in expr for op in ("*", "+", "%", "(", ")"))
                or re.search(r"\s[-/]\s", expr)
            )
        ):
            try:
                tools.calc_value(expr)
                return tools.calc_text(expr)
            except Exception:
                return None
    except Exception:
        return None
    return None


def _note_fallback_text(n):
    """Note-save wala jawab — HONEST (v4.6): kabhi ye vaada mat karo ki
    Muse check karke jawab dega. Muse ye notes nahi padhta. Note save hai,
    aur Ram ko seedha bataya jata hai ki brain jawab nahi de paya aur wo
    Muse se main chat me pooch sakta hai."""
    if brain_mod.has_any_brain():
        return (
            f"📝 Ye mere knowledge base me nahi hai — note #{n} save kar diya hai.\n"
            "Brain se jawab nahi mil paya (quota ya network problem ho sakta hai). "
            "Thodi der baad dobara try karo, ya seedha Muse se main chat me pooch lo."
        )
    return (
        f"📝 Ye mere knowledge base me nahi hai — note #{n} save kar diya hai.\n"
        "⚠️ Mera brain abhi ON nahi hai (koi key set nahi hai), isliye main "
        "iska jawab khud nahi de paya. Seedha Muse se main chat me pooch lo."
    )


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Free text — jawab ka order:
    1. Agar /sikhao ke baad instructions ka wait hai to skill save karo.
    2. Skills me match dhoondho (Ram ki sikhayi hui).
    3. Message me link ho to page padh kar brain se jawab do
       (page padh liya par brain fail ho to seedha batao — KB/note
       fallback me mat giro).
    3b. Built-in tools ka intent (mausam/time/wiki/calc/kholo) — seedha
        tools se jawab do, brain ko bhejne se pehle (v4.6).
    4. Brain (multi-brain, agar koi key hai) — skill + status ke saath.
    5. Knowledge base.
    6. Kuch na mile to note save karo — honest fallback, kabhi ye vaada
       mat karo ki Muse check karke jawab dega."""
    if not _is_owner(update):
        return
    text = (update.message.text or "").strip()
    if not text:
        return
    # 1. Pending /sikhao — ye message us skill ki instructions hai.
    pending = context.user_data.pop("pending_skill", None)
    if pending:
        slug, _ = skillkit.teach_skill(pending, text)
        await update.message.reply_text(
            f"✅ Skill seekh li: {slug}\n"
            "Ab isse related sawal par main ye skill use karunga. /skills se list dekho."
        )
        return
    # 2. Skills pehle.
    skills = skillkit.load_skills()
    sk = skillkit.match_skill(text, skills)
    if sk:
        brain_answer = brain_mod.answer(text, skill=sk, kb_summary=KB_SUMMARY)
        if brain_answer:
            await update.message.reply_text(brain_answer, disable_web_page_preview=True)
            return
        await update.message.reply_text(
            f"🎓 Skill '{sk['name']}' ke hisaab se:\n\n{sk['instructions']}",
            disable_web_page_preview=True,
        )
        return
    # 3. Link intelligence — message me URL ho to page padh kar jawab do.
    urls = tools.extract_urls(text)
    if urls:
        question = text.replace(urls[0], "", 1).strip() or None
        handled = await _answer_about_link(update, urls[0], question)
        if handled:
            return
        # Page padh liya, par brain jawab nahi de paya — seedha batao,
        # KB/note fallback me mat giro (v4.6).
        await update.message.reply_text(
            "🔗 Page padh liya, par brain se jawab nahi mil paya "
            "(network ya quota problem). Thodi der baad dobara try karo."
        )
        return
    # 3b. Built-in tools ka intent (v4.6) — mausam/time/wiki/calc/kholo
    # seedha tools se jawab do, brain ko bhejne se pehle.
    intent_reply = _route_builtin_intent(text)
    if intent_reply:
        await update.message.reply_text(intent_reply, disable_web_page_preview=True)
        return
    # 4. Brain (multi-brain: Gemini -> Groq -> OpenRouter -> Pollinations
    #    -> DeepSeek -> OpenAI -> Anthropic; koi key na ho to None).
    brain_answer = brain_mod.answer(text, skill=None, kb_summary=KB_SUMMARY)
    if brain_answer:
        await update.message.reply_text(brain_answer, disable_web_page_preview=True)
        return
    # 5. Knowledge base.
    answer = _kb_answer(text)
    if answer:
        await update.message.reply_text(answer, disable_web_page_preview=True)
        return
    # 6. Note save karo. Key na ho to seedha batao ki brain ON nahi hai.
    n = _add_note(text, tag="muse-check")
    await update.message.reply_text(_note_fallback_text(n))


async def on_unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_owner(update):
        return
    await update.message.reply_text("Ye command nahi janta. /help se saare commands dekh lo.")


def register_handlers(application):
    """Saare handlers ek jagah — polling (bot.py) aur webhook (render_app.py)
    dono isi ko use karte hain, taaki handler list kabhi alag na ho."""
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(CommandHandler("links", links_cmd))
    application.add_handler(CommandHandler("status", status_cmd))
    application.add_handler(CommandHandler("yaad", yaad))
    application.add_handler(CommandHandler("notes", notes_cmd))
    application.add_handler(CommandHandler("remind", remind))
    application.add_handler(CommandHandler("reminders", reminders_cmd))
    application.add_handler(CommandHandler("files", files_cmd))
    application.add_handler(CommandHandler("skills", skills_cmd))
    application.add_handler(CommandHandler("skill", skill_cmd))
    application.add_handler(CommandHandler("sikhao", sikhao))
    application.add_handler(CommandHandler("mausam", mausam))
    application.add_handler(CommandHandler("wiki", wiki))
    application.add_handler(CommandHandler("calc", calc))
    application.add_handler(CommandHandler("time", time_cmd))
    application.add_handler(CommandHandler("kholo", kholo))
    application.add_handler(CommandHandler("madad", madad))
    application.add_handler(CommandHandler("brain", brain_cmd))
    application.add_handler(CommandHandler("photo", photo))
    application.add_handler(CommandHandler("code", code_cmd))
    application.add_handler(CommandHandler("link", link_cmd))
    application.add_handler(CommandHandler("pdf", pdf_cmd))
    application.add_handler(CommandHandler("app", app_cmd))
    application.add_handler(CommandHandler("video", video_cmd))
    application.add_handler(CommandHandler("github", github_cmd))
    application.add_handler(CommandHandler("render", render_cmd))
    application.add_handler(CallbackQueryHandler(on_button))
    application.add_handler(MessageHandler(filters.Document.ALL, on_document))
    application.add_handler(MessageHandler(filters.PHOTO, on_photo))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    application.add_handler(MessageHandler(filters.COMMAND, on_unknown_command))


def build_application():
    if not BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN env var set nahi hai")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    register_handlers(app)
    return app


def main():
    import sys

    # Local/PC mode: --local flag ya LOCAL_HEALTH=1 env var se health
    # page bhi chalta hai (http://127.0.0.1:8000/health). Render
    # webhook mode me ye nahi chalta — wahan render_app.py ka / hai.
    local_mode = "--local" in sys.argv or os.environ.get("LOCAL_HEALTH", "").strip() == "1"
    health_srv = None
    if local_mode:
        from health import HealthServer

        health_srv = HealthServer(
            skills_fn=lambda: len(skillkit.load_skills()),
            notes_fn=lambda: len(store.list_notes(1000)),
        ).start()
    app = build_application()
    print("Ram Assistant bot chal raha hai (polling)...", flush=True)
    try:
        app.run_polling()
    finally:
        if health_srv:
            health_srv.stop()


if __name__ == "__main__":
    main()
