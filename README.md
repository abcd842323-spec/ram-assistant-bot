# Ram Assistant — Personal Telegram Bot 🤖

Ram Mahadev ka personal assistant bot. Sirf Ram ko jawab deta hai
(Telegram ID `5802852969`) — koi aur message kare to ignore karta hai.
Mobile aur computer — dono se Telegram par chalta hai. Ab mobile
browser se bhi chat kar sakte ho — `/chat` page (PIN-protected) dekho.

## Naya kya hai (10 Dec 2026 — v2 upgrade)

- **🧠 Multi-brain** — Gemini (free, primary) ke saath ab DeepSeek,
  OpenAI aur Anthropic bhi jud gaye — sirf tab jab unki key env me set
  ho. Order: Gemini → DeepSeek → OpenAI → Anthropic, pehla working
  brain jeetta hai. `/brain` se dekho kaun sa ON hai. **DeepSeek /
  OpenAI / Anthropic keys PAID hain** — kharidna ya nahi, sirf Ram ka
  faisla hai. Bina inke bhi bot poora kaam karta hai (Gemini free hai).
- **🖼️ `/photo <prompt>`** — free AI image banao (Pollinations, koi
  key nahi). Jaise: `/photo cute panda with new year hat`
- **💻 `/code <task>`** — brain se code likhwao (jaise
  `/code python EMI calculator banao`), bot file bhejta hai + 2 line
  explanation. Max 300 lines.
- **🎬 `/video <topic>`** — video ki **taiyaari**: Manim scene script
  + English voiceover + shot list — 3 files bhejta hai, aur PC par
  render karne ka exact Claude Code command batata hai.
  ⚠️ **Sachchai: Render (free server) par professional video render
  nahi hota** — na Manim, na FFmpeg render. Bot sirf script/voiceover/
  shot list bana sakta hai. Asli render tumhare PC par Claude Code +
  Manim se hota hai.
- **🐙 `/github repos`** — tumhare GitHub repos + latest commit.
  `GITHUB_PAT` key chahiye (bina key ke bot enable karne ke steps
  batata hai).
- **☁️ `/render status`** — Render services + last deploy.
  `RENDER_API_KEY` chahiye (bina key ke bot steps batata hai).
- **📱 Mobile web chat — `/chat`** — Telegram khole bina, mobile
  browser se bot se baat karo. PIN-protected hai: Render env me
  `CHAT_PIN` set karo (4-8 digit, sirf Ram ko pata ho). PIN na ho to
  page par setup instructions dikhte hain. Rate limit 30/min per IP.
- **🛠️ Built-in tools — bot ab ASLI kaam karta hai!** Bina kisi key
  ke bhi, free APIs se (koi key nahi, koi paisa nahi):
  - `🌤️ /mausam <city>` — live mausam, Open-Meteo se (default: Sonbhadra)
  - `📚 /wiki <topic>` — Wikipedia se chhota summary + link
  - `🧮 /calc <expression>` — safe calculator (sirf numbers + - * / % ** ( ))
  - `🕐 /time` — aaj ki date aur IST time
  - `🔗 /kholo` — sites kholne ke buttons (YouTube, Google, Gmail,
    Blogger, Truelancer, GitHub, Render, ChatGPT, Claude); `/kholo <naam>`
    se ek link seedha
  - `🆘 /madad` — poori list, har kaam ek line me
- **⚠️ Gemini brain band hone par seedha batata hai** — key set nahi hai
  to bot ab ye nahi kehta ki "Muse check karke jawab dega" jaise woh
  khud jawab dega. Ab saaf likhta hai: "Mera Gemini brain abhi ON nahi
  hai (key set nahi hai), isliye main iska jawab khud nahi de paya" —
  aur sawal note karke save kar leta hai.
- **🎓 Skills — bot seekhta hai!** Ram `/sikhao` se koi bhi skill sikha
  sakta hai, aur bot turant use karne lagta hai — restart nahi chahiye.
  Skills `skills/` folder me `SKILL.md` files hain.
- **🧠 Brain (multi-brain)** — `GEMINI_API_KEY` (free) primary hai;
  `DEEPSEEK_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` (paid)
  set hon to wo bhi try hote hain. Key na ho ya call fail ho to bot
  chupchaap purane knowledge-base/skills jawab par wapas aa jata hai —
  koi error nahi dikhta. `/brain` se status dekho.
- **❤️ Health page (PC par)** — `python bot.py --local` chalao to
  http://127.0.0.1:8000/health par JSON status aur `/` par status page
  milta hai. Render mode me ye nahi chalta.
- **📊 Knowledge base 10 Dec 2026 tak update** — Stickman Video 9,
  Mindset Video 2, mxo blog, PPF Calculator, TeePublic ticket, AI Force
  League, Truelancer, hotels — sab taza status.

**Ye bot kya karta hai:**
- 🧠 **Multi-brain chat** — Gemini (free) + DeepSeek / OpenAI /
  Anthropic (paid, optional). `/brain` se status dekho.
- 🖼️ **AI photo** — `/photo <prompt>` (Pollinations, free, koi key nahi)
- 💻 **Code likhna** — `/code <task>` (brain se, file bhejta hai)
- 🎬 **Video prep** — `/video <topic>` (Manim script + voiceover +
  shot list; render PC par hota hai, server par nahi)
- 🐙 **GitHub** — `/github repos` (GITHUB_PAT chahiye)
- ☁️ **Render** — `/render status` (RENDER_API_KEY chahiye)
- 📱 **Mobile web chat** — `/chat` page (CHAT_PIN chahiye)
- 🛠️ **Built-in tools** — `/mausam`, `/wiki`, `/calc`, `/time`, `/kholo`,
  `/madad` (upar dekho) — ye bina kisi key ke bhi chalte hain.
- ❓ Sawalon ka jawab — blog, pack (₹199, UPI `8543083014@mbk`),
  Truelancer, Fiverr, Upwork, LittleMRhymes, Bhai_740, KDP ebook, PayPal,
  UserTesting / Userlytics / TesterWork, Stickman channels, TeePublic,
  AI Force League — in sab par built-in knowledge base hai (10 Dec 2026
  tak ka status).
- 🎓 Jo skill sikhaoge, wo seekh kar use karega — `/sikhao` dekho.
- 📝 Jo sawal knowledge base me nahi hai, use note karke save kar leta hai
  taaki Muse baad me check kar sake.
- 📝 `/yaad <text>` — note save karo, `/notes` — notes dikhao
- ⏰ `/remind <text>` — reminder save karo, `/reminders` — reminders dikhao
- 🔗 `/links` — Ram ke saare important links (blog, pack, Truelancer,
  Fiverr, Upwork, YouTube, Pinterest, Instagram, Threads, LinkedIn...)
- 📊 `/status` — sab kaam ka current status, ek jagah
- 📁 Photo ya document bhejo — `data/files/` me save ho jata hai,
  `/files` se list dekho
- ❓ `/help` — saare commands

**Ye bot kya NAHI karta:**
- Kisi aur ki website/app hack nahi karta, kisi ka data nahi nikalta,
  koi scraping nahi karta — sirf Ram ke apne kaam ke liye hai.
- Reminder **save** karta hai, lekin waqt par khud message bhej ke yaad
  nahi dilata — `/reminders` se list dekhni padti hai. (Timed alerts ke
  liye alag cron chahiye hota hai, jo is free bot me nahi hai.)

## Skill sikhana — 2 examples

**Example 1 — ek message me:**
```
/sikhao hashtag | Har video ke liye 5 hashtags do, English me, # se shuru, har hashtag alag line me.
```
Bot: `✅ Skill seekh li: hashtag`

**Example 2 — do message me:**
```
/sikhao morning-report
```
Bot: `📝 Skill 'morning-report' — ab uske instructions bhejo`
```
Roz subah pehle /status, phir Truelancer ke naye jobs, phir aaj ka plan — teeno ek message me, Hinglish me, chhota.
```
Bot: `✅ Skill seekh li: morning-report`

Phir jab bhi Ram "morning report" ya "hashtag" poochhega, bot wahi
skill use karke jawab dega. `/skills` se list, `/skill <naam>` se ek
skill dekho. Skill turant live hoti hai — restart nahi chahiye.

## Files

| File | Kaam |
|---|---|
| `bot.py` | Saare handlers — polling se bhi chal sakta hai (local/PC) |
| `render_app.py` | Flask webhook app + mobile web chat `/chat` — Render par ye chalta hai |
| `tools.py` | Built-in tools — mausam, wiki, calc, time, kholo, photo (sirf stdlib) |
| `brain.py` | Multi-brain — Gemini (free) + DeepSeek/OpenAI/Anthropic (paid, optional) |
| `integrations.py` | GitHub + Render API (keys na hon to enable steps batata hai) |
| `tests/` | Tests — `bash tests/run_tests.sh` se chalao |
| `skillkit.py` | Skills load/match/teach karne ka code |
| `health.py` | Local health page — 127.0.0.1:8000 (sirf PC mode) |
| `skills/` | Seekhi hui skills — har ek `SKILL.md` file |
| `requirements.txt` | Local run ke liye (sirf python-telegram-bot) |
| `requirements-render.txt` | Render ke liye (PTB + Flask + gunicorn) |
| `render.yaml` | Render Web Service config (build + start command) |
| `Procfile` | Backup — Render/Heroku style start command |
| `.env.example` | Token/key ka format (copy karke `.env` banao) |
| `install-ram-bot.bat` | PC par double-click installer |
| `data/` | Notes/reminders JSON + bheji hui files yahan save hoti hain |

## Do tareeke — Render (24x7) ya PC (jab chalu ho)

### Tareeka 1 — Render par (24x7, recommended)
1. GitHub par naya repo banao — jaise `ram-assistant-bot`, is folder ki
   saari files push karo (Muse se kara sakte ho).
2. [render.com](https://render.com) → New → **Web Service** → repo connect
   - Build Command: `pip install -r requirements-render.txt`
   - Start Command: `gunicorn --bind 0.0.0.0:$PORT render_app:app`
   - Instance Type: Free, Region: Singapore
3. Environment variables: `TELEGRAM_BOT_TOKEN` = BotFather token,
   `OWNER_ID` = `5802852969` (render.yaml me pehle se hai).
   Optional: `GEMINI_API_KEY` = free Gemini key (neeche dekho),
   `CHAT_PIN` = mobile web chat ka PIN.
   Baaki optional keys (neeche "Keys" section dekho) — sab Render →
   Environment me daalne hain, kabhi chat me nahi.
4. Webhook set karo (browser me, TOKEN ki jagah apna token):
   `https://api.telegram.org/bot<TOKEN>/setWebhook?url=https://ram-assistant-bot.onrender.com/webhook`
   Jawab me `{"ok":true,...}` aana chahiye.
5. Test: bot ko `/start` bhejo. Health: `https://ram-assistant-bot.onrender.com/`
   Mobile chat: `https://ram-assistant-bot.onrender.com/chat` (CHAT_PIN set ho to)

### Tareeka 2 — Apne PC par (double-click, 5 minute)
1. `install-ram-bot.bat` par double-click karo.
2. Python nahi hai to winget se install hoga — phir dobara double-click karo.
3. `.env` Notepad me khulega — `TELEGRAM_BOT_TOKEN=` ke baad apna
   BotFather token paste karo, Save karke band karo.
4. Bot start ho jayega + health page: http://127.0.0.1:8000/health
5. PC band hote hi bot band ho jayega. Dobara chalane ke liye phir
   `install-ram-bot.bat` par double-click karo.

## Bot banao — @BotFather (pehli baar, 2 minute)
1. Telegram me `@BotFather` kholo → `/newbot`
2. Naam do — jaise `Ram Assistant`
3. Username do — jaise `ram_assistant_bot` (unique hona chahiye, `_bot` se khatm)
4. BotFather ek **token** dega (jaise `123456:ABC-DEF...`). **Token kisi ko
   mat bhejo, chat me mat likho** — sirf `.env` ya Render ke Environment
   me daalna hai.

## Gemini free key (brain ke liye — free)
1. https://aistudio.google.com kholo, apne Google account se sign in karo.
2. **Get API key** → **Create API key** → key milegi (free tier).
3. PC par: `.env` me `GEMINI_API_KEY=<key>` daalo.
   Render par: Environment → Add → `GEMINI_API_KEY` = key.
4. Key kisi ko mat bhejo, chat me mat likho. Key na ho to bot bina
   brain ke bhi poora kaam karta hai — skills aur knowledge base se.

## Dusri keys (sab optional — bina inke bhi bot poora kaam karta hai)

| Env var | Kaam | Kahan se milegi | Paise? |
|---|---|---|---|
| `GEMINI_API_KEY` | Brain (primary) | aistudio.google.com → Get API key | FREE |
| `DEEPSEEK_API_KEY` | Brain 2 | platform.deepseek.com → API Keys | PAID (cheap) |
| `OPENAI_API_KEY` | Brain 3 | platform.openai.com/api-keys | PAID |
| `ANTHROPIC_API_KEY` | Brain 4 | console.anthropic.com → API Keys | PAID |
| `GITHUB_PAT` | `/github repos` | github.com/settings/tokens → Generate new token (classic), `repo` scope | FREE |
| `RENDER_API_KEY` | `/render status` | dashboard.render.com → Account Settings → API Keys | FREE |
| `CHAT_PIN` | Mobile web chat `/chat` | Khud koi 4-8 digit PIN socho — koi account nahi chahiye | FREE |

**Paid keys kharidna ya nahi, sirf Ram ka faisla hai.** Bot kabhi khud
account ya key nahi banata. Koi key na ho to wo feature "kaise enable
karein" batata hai — kabhi crash nahi karta. Keys sirf Render ke
Environment (ya PC par `.env`) me daalni hain — **kabhi chat me mat
likho, kisi ko mat bhejo**.

## Render free tier ki sachchai (important)

- **~15 min idle ke baad service so jati hai**, agle message par ~30-60 sec
  me jaagti hai. Pehla message slow ho sakta hai — ye normal hai.
- **750 free hours/month** — poora mahina chalane ke liye kaafi hai.
- **Disk ephemeral hai:** Render free tier par `data/` (notes, reminders,
  bheji hui files) **redeploy ya restart par delete ho sakti hai**.
  `skills/` folder git me jata hai, isliye seekhi hui skills safe rehti
  hain — lekin notes ki backup lo.
- **Keep-alive:** har ~10 min me `GET /` par ping (UptimeRobot free, ya
  Muse ka cron) bot ko jagaye rakhta hai.

## Honest limits — ye bot kya nahi kar sakta

- **Phone ki app khud nahi khol sakta** — `/kholo` sirf link/button
  bhejta hai; tap karne par site tumhare browser me khulti hai.
  "YouTube kholo" bolne par bot link dega, app khud nahi kholega —
  ye Telegram ki limit hai, bot ki nahi.
- **Video render nahi kar sakta** — Render (free server) par Manim /
  FFmpeg render nahi hota. `/video` sirf script + voiceover + shot
  list banata hai; asli render PC par Claude Code + Manim se hota hai.
- **Web browse nahi kar sakta jaise Muse karta hai** — bot sirf
  fixed free APIs (mausam, Wikipedia, Pollinations) use karta hai.
  Koi bhi site khol kar padhna, form bharna ya search karna uske bas
  ki baat nahi.
- **PC band = bot band** (PC wale tareeke me). 24x7 ke liye Render use karo.
- **Free Render idle par so jata hai** — ~15 min baad pehla reply
  ~50 sec late ho sakta hai. Uske baad normal chalega.
- **Gemini free tier ki limits hoti hain** (requests/minute, daily quota).
  Limit cross ho to bot chupchaap agle brain ya knowledge-base jawab
  par wapas aa jata hai.
  **Koi brain key set nahi hai to brain bilkul kaam nahi karta** — tab bot seedha
  batata hai ki brain ON nahi hai, aur sawal note karke save kar leta hai.
- **Ye bot PC ke files, video rendering ya YouTube Studio uploads nahi kar
  sakta.** Telegram bot sirf message bhej sakta hai — wo computer par
  baith kar kaam nahi kar sakta. Asli power ke liye apne PC par
  **Claude Code** chahiye — setup guide:
  `~/workspace/your_files/apna-assistant-setup-5-dec.md`
  (aur double-click installer: `claude-code-install.bat`).
  Claude Code + Telegram mil kar wahi karte hain jo Muse karta hai.
- **Knowledge base static hai** — status badle to `bot.py` me
  `KNOWLEDGE_BASE` / `STATUS_TEXT` update karna padega, phir dobara
  deploy karna padega. (Skills isse alag hain — wo /sikhao se turant
  update ho jati hain.)

## Local test (optional)

```bash
cd ram-assistant-bot
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # .env me apna token bharo
LOCAL_HEALTH=1 python3 bot.py --local
# Health: http://127.0.0.1:8000/health
```

## Tests — `bash tests/run_tests.sh`

Tests (pytest) — calculator, mausam, wiki, time, kholo, photo,
multi-brain (Gemini/DeepSeek/OpenAI/Anthropic, mocked), /code aur
/video (mocked brain), GitHub/Render integrations (mocked + key-off),
mobile web chat `/chat` (PIN + rate limit), /madad text, fallback
message (koi brain ON na ho), handler wiring, skillkit regression
(3 seed skills), Render health endpoint. Live API tests (Open-Meteo,
Wikipedia, Pollinations) network fail hone par skip hote hain, fail nahi.

```bash
bash tests/run_tests.sh   # pehli baar /tmp me test venv banata hai
```

Koi naya tool ya command add karo to uska test bhi `tests/` me add karo.
