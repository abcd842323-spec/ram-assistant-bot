# Ram Assistant — Personal Telegram Bot 🤖

Ram Mahadev ka personal assistant bot. Sirf Ram ko jawab deta hai
(Telegram ID `5802852969`) — koi aur message kare to ignore karta hai.
Mobile aur computer — dono se Telegram par chalta hai. Ab mobile
browser se bhi chat kar sakte ho — `/chat` page (PIN-protected) dekho.

## Naya kya hai (10 Dec 2026 — v4.7: "all-skills" release, v4.6 fix + baaki saari skills)

- **🧭 v4.6 fix included** — free-text intent routing (mausam/time/wiki/calc seedha built-in tools se), honest fallback (koi "Muse check karke" vaada nahi), link + brain fail par seedha message, brain prompt se deflection hataya, KB refresh. (Details v4.6 section me neeche.)
- **🎁 11 nayi skills** — 10 Dec ke verified reel batch ke baaki saare (45 + 11 = 56 total). Hinglish me, har ek me free-vs-paid sachchai ke saath:
  - **Claude Code plugins:** `ponytail` (chhota code, kam tokens), `graphify` (codebase → knowledge graph, grep ke bajaye query), `agent-skills` (25 skills, senior-engineer workflow: spec → plan → build → test → review → ship). Install order: Agent Skills, Ponytail, Graphify, phir OmniRoute last (OmniRoute pehle se sikhaya hua hai).
  - **Mobile / video:** `xtool` (Mac ke bina Linux/WSL se iPhone app build + install — free Apple ID 7 din me expire, App Store $99/year, spare Apple ID use karo), `claude-video-sfx` (Earshot 922 sounds + SFXWright shot→sound sync + Openverse API, source=freesound + license=cc0 filter), `muse-video-editing-setup` (FFmpeg/Node/Remotion/Three.js/Whisper/Kokoro stack, reference-video analysis, skill-file method, 10-second test clip discipline).
  - **Claude skills:** `install-any-github-skill` (clone → ZIP → Claude me upload; pehle SKILL.md padho + SkillSpector scan; plugin upload paid plan, plain Skills upload kisi bhi plan par).
  - **🔒 Security testing (guarded):** `claude-red-security-testing` (Claude Red, 78 skills), `ai-bug-bounty-workflow` (concept only), `devtools-security-testing` (Network tab / Copy as cURL — apni sites ki debugging), `airgorah-wifi-auditing` (apne WiFi ki jaanch — Linux-only). **HARD RULE har ek me likha hai: SIRF Ram ki apni systems ya written authorisation wale test par; kisi aur ki site/network par kabhi nahi — bina permission ke testing ILLEGAL hai. Aisi request par bot mana karta hai.**
  - **Nahi sikhaya:** #89 FTP wget trick (CTF-only, koi skill value nahi), koi SCAM item nahi.
- **🧠 Multi-brain wiring — LiteLLM proxy (optional, self-hosted):** `brain.py` me naya optional brain — `LITELLM_BASE_URL` set ho (jaise apne server par `http://localhost:4000`) to bot us proxy ko OpenAI-compatible endpoint ki tarah try karta hai (order: Gemini → Groq → OpenRouter → LiteLLM → Pollinations → DeepSeek → OpenAI → Anthropic). FreeLLMAPI ka local endpoint bhi yahin point kar sakta hai. **Sachchai: ChatGPT aur Claude ka KOI free API tier nahi hai** — proxy ke peeche jo model/key lagayoge, usi ka bill/limit lagega; ye "free Claude" nahi banata. **Puter server se wire nahi ho sakta** (browser JS only hai) — use karne ke liye `puter-free-models` skill dekho. Hugging Face Inference abhi bhi wire nahi hai (free credit band hai, HTTP 402).

## Naya kya hai (10 Dec 2026 — v4.6: "faltu kam" fix, Ram ki shikayat 13:35 IST)

- **🧭 Free-text intent routing** — `on_text` ab brain se PEHLE built-in tools check karta hai: "aaj mausam kaisa hai" → live mausam, "kitne baje hain" → IST time, "wiki Taj Mahal" → Wikipedia summary, "12*8" → hisaab, "youtube kholo" → link. Patterns conservative hain — unsure ho to brain/KB flow jaise chalta tha waise chalta hai (date jaisi "12-8" calc nahi banti, "mausam par kavita likho" weather nahi banta).
- **📝 Honest fallback** — note-save jawab me ab kabhi ye vaada nahi: "Muse check karke jawab dega" hata diya (Muse ye notes nahi padhta). Ab seedha batata hai: note save hai, brain jawab nahi de paya (quota/network ho sakta hai), dobara try karo ya Muse se main chat me pooch lo.
- **🔗 Link + brain fail** — page padh liya par brain jawab na de paye to seedha "Page padh liya, par brain se jawab nahi mil paya" — KB/note fallback me nahi girta.
- **🧠 Brain prompt deflection hataya** — `brain.py` ke dono prompts se "'mujhe ye nahi pata, Muse ko note kar diya'" hata diya; model ab seedha "mujhe ye nahi pata" kehta hai, kisi aur ko note karne ka vaada kiye bina.
- **📊 KB refresh (10 Dec shaam)** — AI Force League trail 100% COMPLETE (+6,100 points, all 15 steps), pehla session Sat 12 Dec 11:00 IST; TeePublic support ne 10 Dec 14:13 IST ko browser console screenshot manga, evidence reply bhej diya gaya; Stickman What If Video 9 LIVE 10 Dec 07:30 IST; mxo blog posts Percentage, Age, EMI Calculator; bot 45 skills + PWA live.

## Naya kya hai (10 Dec 2026 — v4.5: 4 nayi skills, reels #70, #71, #74, #75 se)

- **🎁 4 nayi skills** — 10 Dec ke verified reel batch (#70, #71, #74, #75) se sikhayi gayi (41 + 4 = 45 total). Hinglish me, har ek me free-vs-paid sachchai ke saath:
  - **Multi-brain / Git:** `litellm-multi-brain-router` (ek OpenAI-format gateway se 100+ LLMs — routing, fallback, spend tracking; paid models free nahi hote, sirf access ek jagah aata hai), `git-rescue` (stash, reset vs revert, rebase vs merge, cherry-pick, bisect — exact commands ke saath).
  - **Repo / coding:** `gitingest` (public GitHub repo → ek AI-readable digest, gitingest.com URL swap ya CLI; bade repo ke liye Exclude box; development Aug 2025 se thanda hai, service abhi chal rahi hai), `freebuff-free-coding-agent` (free ad-funded coding agent — Desktop, CLI, browser builder + free hosting; free tier 30 hours/day, data-for-training caveat).
  - **Nahi sikhaya:** #69/#72 (deleted reels, kuch sikhane layak nahi), #73 (FreeLLMAPI + OmniRoute pehle se sikhaye hue — v4.2/v4.3), #76 (bug-bounty demo, dual-use — bot exploitation nahi sikhata), koi SCAM item nahi.

## Naya kya hai (10 Dec 2026 — v4.4: 3 nayi skills, reels #66–68 se)

- **🎁 3 nayi skills** — 10 Dec ke verified reel batch (#66–68) se sikhayi gayi (38 + 3 = 41 total). Hinglish me, har ek me free-vs-paid sachchai ke saath:
  - **Research/design:** `crawl4ai` (free Python crawler — public page → clean Markdown/JSON, robots.txt ka samman karo), `astryx-design-system` (Meta ka open-source design system, 150+ components, beta, React 19+ chahiye).
  - **Free alternatives:** `free-software-replacements` (9 verified open-source repos — OpenSEO blog keywords/rank ke liye, VoiceStudio free local voiceovers ke liye, OpenWhisper Claude Code me bol kar prompt likhne ke liye; caveats: OpenSEO data DataForSEO key mangta hai ~$0.02/check, Open-Higgsfield generation provider keys se bill hota hai, VoiceStudio default weights non-commercial).
  - **Nahi sikhaya:** #65 Claude Red (offensive security, dual-use — bot pentesting nahi sikhata), koi SCAM item nahi.

## Naya kya hai (10 Dec 2026 — v4.3: 12 nayi skills, reels #59–63 se)

- **🎁 12 nayi skills** — 10 Dec ke verified reel batch (#59–63) se sikhayi gayi (26 + 12 = 38 total). Hinglish me, har ek me free-vs-paid sachchai ke saath:
  - **AI tools:** `gamma-presentations` (topic → deck ~30s, free tier limits), `napkin-diagrams` (text → diagram, free tier limits), `notebooklm-podcast` (PDF/notes → podcast, free tier limits), `goblin-task-breakdown` (bade kaam ko chhote steps me todo).
  - **Claude Code:** `omniroute-model-routing` (limit par mid-task model switch, apni keys se — infinite Anthropic usage nahi), `headroom-token-compression` (junk hatakar bill kam — asli saving ~15–20%, 60–95% wala daava jhootha), `marketingskills` (Corey Haines, 50+ skills, MIT).
  - **Local AI:** `comfyui-local-ai` (free node-based image/video/audio/3D, PC par chalta hai, 4GB VRAM — bot khud nahi chala sakta, guide only).
  - **Claude skills:** `humanizer` (apne scripts ko natural karo — sirf apne content par, dhokha dene ke liye nahi), `last30days` (pichhle 30 din ki research, social + web), `archify` (idea → interactive clickable diagram).
  - **Self-hosting:** `phreshos-self-hosted-system` (open-source self-hosted system, `npm install --global @phreshos/cli` — abhi experimental, production ke liye nahi).
  - **Nahi sikhaya:** #60 se Humanizer do baar nahi (sirf #62 wala ek file), Anthropic business plugins (Claude-app-only), Picsart Flow (NOT USEFUL).

## Naya kya hai (10 Dec 2026 — v4.2: 2 nayi skills + PWA live)

- **📱 Ram Assistant PWA live** — https://ram-assistant-bot.onrender.com/app/ par installable app: mobile home screen se kholo, PIN se chat karo (same Render backend, isliye `/api/chat` par CORS problem nahi). `pwa/` folder me files hain (index, app.js, styles, manifest, service worker, SVG icon).
- **🆓 `puter-free-models` skill** — Puter free account se browser me 400+ models + Claude Code tutorial; "secret step" sirf UI navigation hai. Caveats ke saath: model ke naam Puter ke labels hain ("Claude Fable 5.2" ka Anthropic source nahi hai — ye Fable phishing se alag cheez hai), "free, unlimited" fair-use limits ke andar hai; creator ka WhatsApp channel join mat karo.
- **🔀 `freellmapi-router` skill** — FreeLLMAPI local router (GitHub tashfeenahmed/freellmapi, MIT, ~28K stars) 34 providers ke free tiers ke upar; `setup-claude` command, auto-fallback. Caveats ke saath: ~7.4B tokens/month stacked total hai (per-user grant nahi), no frontier models, din ke end me quality gir sakti hai, personal use ke liye hai. (24 + 2 = 26 total skills; #58 Picsart Flow NOT USEFUL hai, isliye nahi sikhaya.)

## Naya kya hai (10 Dec 2026 — v4.1: Claude Explore skill)

- **🔍 `claude-explore` skill** — Claude Explore (9 Dec 2026 beta, claude.ai/explore) ka guide: public apps gallery browse karo, "Make your own" se private copy banao, seedhe shabdon me changes bolo — bina coding ke. Caveats ke saath: apni copy ke liye Claude account chahiye, public username Ultra (paid) perk hai, aur ye bot khud is tarah app nahi bana sakta — sirf rasta samjha sakta hai. (23 + 1 = 24 total skills)

## Naya kya hai (10 Dec 2026 — v4: 20 nayi skills)

- **🎓 20 nayi skills** — 10 Dec ke verified reel batch se sikhayi gayi (3 seed + 20 = 23 total). Hinglish me, har ek me free-vs-paid sachchai ke saath:
  - **Free AI coding:** `qwen4-local-setup` (Ollama + Claude Code, offline), `nvidia-nim-free` (Nemotron 3 Ultra free endpoint, ~40 req/min, 10k/day), `claude-code-plugins-essentials` (Playwright, Headroom, Humanizer, Marketing Skills), `claude-code-plugins-safety` (SkillSpector scan, Ponytail, Agent Reach, free-model router), `claude-code-templates` (1,980+ components, aitmpl.com), `claude-agent-sdk` (Python se Claude Code chalao — paid credits chahiye), `devtoys` (30+ offline dev tools).
  - **Apna assistant:** `openjarvis` (Stanford ka free local Jarvis + morning digest), `harness2-self-improvement` (Propose-Probe-Compose + lessons library), `microsoft-clarity-mcp` (free analytics Claude Code se jodo), `edgeever-notes` (free self-hosted notes).
  - **Content & design:** `uplika-marketing-team` (8-department blueprint — Claude Pro/Max chahiye), `open-montage-clip-factory` (long video → Shorts, AI clips ~$1-3), `nano-banana-3` (image element-editing: isolate, layers, hex recolor, transparent export), `ai-literacy-basics` (loss, perplexity, post-training seedhi bhasha me).
  - **Commands/workflows:** `/github` (`github-command` — GitDiagram/Gitingest/github.dev, public repos only), `/diagram` (`diagram-command` — branded HTML/SVG diagrams), `/review` (`review-workflow` — second-model review + integration test + security checklist), `/design` (`design-command` — 7-prompt agency brief).
  - **SCAM items kabhi nahi sikhaye gaye** — Claude Fable/Ads phishing, "uncensored models illegal" bait, ₹10,700/day WhatsApp funnel — ye bot ko nahi sikhaye gaye aur kabhi nahi sikhaye jayenge.

## Naya kya hai (10 Dec 2026 — v3 upgrade)

- **🧠 FREE brains aur jud gaye** — Gemini (free, primary) ke saath ab
  **Groq** (free key, no card — 30 req/min, 1,000 req/day, model
  `openai/gpt-oss-120b`) aur **OpenRouter** (free key, no card — `:free`
  models, 20 req/min, 50 req/day, model `openrouter/free`) bhi jud gaye.
  **Pollinations text** (koi key nahi — 1 req/45 sec, 100/day) ab
  last-resort fallback hai. Order: Gemini → Groq → OpenRouter →
  Pollinations → DeepSeek → OpenAI → Anthropic. `/brain` se dekho
  kaun sa ON hai. **Hugging Face Inference API ko brain ke roop me
  wire NAHI kiya** — Oct/Nov 2026 se free accounts ko koi inference
  credit nahi milta (calls HTTP 402 fail hote hain), isliye wo paid-only
  hai. Groq/OpenRouter keys free hain (console.groq.com /
  openrouter.ai/keys) — neeche "Keys" table dekho.
- **🔗 Link intelligence — "link do, kaam karo"** — koi bhi message me
  link bhejo, ya `/link <url> [sawal]` likho — bot page padh kar us par
  jawab/summary deta hai (title + meta description + page text, max
  ~8,000 chars, brain ko bhejta hai). YouTube link par page ka title/
  description padhta hai (transcript nahi). Facebook share link login
  wall par fail ho to Hinglish me seedha batata hai — kabhi crash nahi.
- **📄 `/pdf <topic>`** — brain se structured PDF banao (headings +
  bullets), bot real PDF file bhejta hai. PDF Roman-script
  (Hinglish/English) me banta hai — Devanagari '?' ban jata hai
  (fpdf2 core fonts sirf latin-1 hain).
- **📱 `/app <idea>`** — brain se ek single-file HTML app banao (inline
  CSS+JS, mobile-friendly), bot file bhejta hai. File ko browser me
  kholo, app chal jayega. Max 400 lines.
- **🎬 `/video` — EXPERIMENTAL free video try** — pehle wahi prep
  (Manim script + voiceover + shot list) banti hai, phir bot ek REAL
  free video try karta hai: Hugging Face ZeroGPU public Space
  (Wan 2.2, Gradio API, no card). ⚠️ **Sachchai: free ZeroGPU quota
  sirf ~5 min/day hai (free HF account + token), anonymous quota usse
  bhi kam/shared hai — aksar khatam milti hai.** Video ban gaya to bot
  yahin bhej dega (1-sec clip, 2-10 min lag sakte hain), nahi bana to
  honest reason batayega aur prep files hi kaam aayengi. Flow/Veo/Kling
  PAID hain — unhe wire nahi kiya. `HF_TOKEN` (free HF account token)
  lagao to tumhari apni 5 min/day quota milti hai.
- **🧠 `/brain` ab saare brains dikhata hai** — keyed brains ke saath
  Pollinations (free, no key) bhi, aur har ek ki free limit.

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
- **⚠️ Brain jawab na de paye to seedha batata hai** — brain fail ho
  (quota/network) ya key set na ho, to bot kabhi ye vaada nahi karta ki
  "Muse check karke jawab dega" — Muse ye notes nahi padhta. Note save
  karke seedha batata hai: brain se jawab nahi mil paya, dobara try karo
  ya Muse se main chat me pooch lo.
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
- 🧠 **Multi-brain chat** — Gemini (free) + Groq / OpenRouter (free,
  no card) + **LiteLLM proxy (optional, self-hosted — `LITELLM_BASE_URL`
  set ho to)** + Pollinations text (free, no key) + DeepSeek / OpenAI /
  Anthropic (paid, optional). `/brain` se status dekho.
  **ChatGPT/Claude ka koi free API tier nahi hai** — LiteLLM proxy
  "free Claude" nahi banata; Puter browser-only hai, server se wire
  nahi ho sakta (skill dekho).
- 🔒 **Security-testing skills sirf guarded hain** — Claude Red,
  bug-bounty workflow, DevTools testing, Airgorah: **sirf Ram ki apni
  systems ya written authorisation wale test par**; kisi aur ki
  site/network par bot mana karta hai (bina permission ke testing
  illegal hai).
- 🔗 **Link intelligence** — link wala message ya `/link <url> [sawal]`
  (page padh kar jawab/summary)
- 📄 **PDF banao** — `/pdf <topic>` (brain se, file bhejta hai)
- 📱 **HTML app banao** — `/app <idea>` (brain se, single-file, file bhejta hai)
- 🖼️ **AI photo** — `/photo <prompt>` (Pollinations, free, koi key nahi)
- 💻 **Code likhna** — `/code <task>` (brain se, file bhejta hai)
- 🎬 **Video prep + experimental free video** — `/video <topic>` (Manim
  script + voiceover + shot list; phir HF ZeroGPU se 1-sec clip try —
  quota khatam ho to sirf prep milti hai)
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
| `tools.py` | Built-in tools — mausam, wiki, calc, time, kholo, photo, **link intelligence** (page fetch + HTML strip) (sirf stdlib) |
| `brain.py` | Multi-brain — Gemini (free) + **Groq/OpenRouter (free, no card) + Pollinations text (no key, fallback)** + DeepSeek/OpenAI/Anthropic (paid, optional) |
| `pdfgen.py` | PDF generator — brain ke structured text se real PDF (fpdf2) |
| `video_gen.py` | **EXPERIMENTAL** free video — HF ZeroGPU public Space, Gradio API (quota-limited) |
| `integrations.py` | GitHub + Render API (keys na hon to enable steps batata hai) |
| `tests/` | Tests — `bash tests/run_tests.sh` se chalao |
| `skillkit.py` | Skills load/match/teach karne ka code |
| `health.py` | Local health page — 127.0.0.1:8000 (sirf PC mode) |
| `skills/` | Seekhi hui skills — har ek `SKILL.md` file |
| `requirements.txt` | Local run ke liye (sirf python-telegram-bot) |
| `requirements-render.txt` | Render ke liye (PTB + Flask + gunicorn + **fpdf2**) |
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
| `GROQ_API_KEY` | Brain 2 | console.groq.com → API Keys | FREE, no card (30/min, 1,000/day) |
| `OPENROUTER_API_KEY` | Brain 3 | openrouter.ai/keys | FREE, no card (:free models, 20/min, 50/day) |
| `LITELLM_BASE_URL` | LiteLLM proxy brain (optional, self-hosted) | Apna LiteLLM server (jaise http://localhost:4000) — `litellm-multi-brain-router` skill dekho | FREE/PAID proxy ke peeche wale model par depend karta hai — "free Claude" nahi banata |
| `LITELLM_API_KEY` | LiteLLM proxy key (optional — proxy bina auth ke bhi chal sakta hai) | Apne LiteLLM proxy ki key | Proxy ki setting par depend karta hai |
| `LITELLM_MODEL` | LiteLLM proxy ko kaun sa model bhejna hai | Proxy ki config.yaml se match karo (default: `gemini/gemini-2.0-flash`) | — |
| `HF_TOKEN` | Experimental free video ki apni quota | huggingface.co/settings/tokens (free account) | FREE, no card (~5 min/day ZeroGPU) |
| `DEEPSEEK_API_KEY` | Brain | platform.deepseek.com → API Keys | PAID (cheap) |
| `OPENAI_API_KEY` | Brain | platform.openai.com/api-keys | PAID |
| `ANTHROPIC_API_KEY` | Brain | console.anthropic.com → API Keys | PAID |
| `GITHUB_PAT` | `/github repos` | github.com/settings/tokens → Generate new token (classic), `repo` scope | FREE |
| `RENDER_API_KEY` | `/render status` | dashboard.render.com → Account Settings → API Keys | FREE |
| `CHAT_PIN` | Mobile web chat `/chat` | Khud koi 4-8 digit PIN socho — koi account nahi chahiye | FREE |

**Pollinations text ko koi key nahi chahiye** — wo bina key ke brain
fallback hai (1 req/45 sec, 100/day, best-effort). **Hugging Face
Inference API ko brain ke roop me wire NAHI kiya** — Oct/Nov 2026 se
free accounts ko koi inference credit nahi milta (HTTP 402), isliye
wo paid-only hai.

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
  FFmpeg render nahi hota. `/video` pehle script + voiceover + shot
  list banata hai, phir ek EXPERIMENTAL free video try karta hai
  (Hugging Face ZeroGPU public Space — free quota sirf ~5 min/day,
  anonymous quota usse bhi kam/shared; aksar khatam milti hai). Video
  ban gaya to 1-sec clip bhej dega, nahi bana to honest reason batayega.
  Flow/Veo/Kling PAID hain — wire nahi kiye. Asli render PC par
  Claude Code + Manim se hota hai.
- **Link padh sakta hai, par login-wall nahi** — `/link` aur link wale
  message par bot page ka text padh kar jawab deta hai (YouTube ka
  title/description bhi). Facebook/Instagram ke login-wall links,
  JS-only pages aur PDF/image links nahi padh pata — seedha batayega.
- **PDF sirf Roman-script me** — `/pdf` Devanagari '?' bana deta hai
  (fpdf2 core fonts latin-1 only). Hinglish/English PDF sahi banta hai.
- **Web browse nahi kar sakta jaise Muse karta hai** — bot sirf
  fixed free APIs (mausam, Wikipedia, Pollinations) aur `/link` se
  diye gaye page ko padh sakta hai. Khud search karna, form bharna ya
  koi bhi site khol kar padhna uske bas ki baat nahi.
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
multi-brain (Gemini/Groq/OpenRouter/Pollinations/DeepSeek/OpenAI/
Anthropic, mocked), /code, /link, /pdf, /app aur /video (mocked brain),
experimental free video (mocked Gradio join/SSE/download + quota error),
GitHub/Render integrations (mocked + key-off),
mobile web chat `/chat` (PIN + rate limit), /madad text, fallback
message (koi brain ON na ho), handler wiring, skillkit regression
(3 seed skills), Render health endpoint. Live API tests (Open-Meteo,
Wikipedia, Pollinations) network fail hone par skip hote hain, fail nahi.

```bash
bash tests/run_tests.sh   # pehli baar /tmp me test venv banata hai
```

Koi naya tool ya command add karo to uska test bhi `tests/` me add karo.
