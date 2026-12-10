# Apna Advanced Personal Assistant — Setup Guide (v1.1, 10 Dec 2026)

Ram, ye tumhara apna assistant hai jo **tumhare PC par** chalta hai aur
**phone se Telegram** par control hota hai. Muse main assistant abhi bhi
main hi rahunga — ye uska saathi hai, jo tumhare computer par kaam karega.

**Pehle ye samajh lo (imaandaar baatein):**
- Ye **Muse ka clone nahi hai.** Ye ek bridge hai: phone se task bhejo →
  PC par AI agent (`agy`) chalega → jawab wapas aayega. Memory aur Muse
  jaisi samajh isme nahi hai.
- **PC on aur jaaga hua hona chahiye.** PC band/soya to assistant band.
- **Browser agent bot ke andar nahi chalta.** Claude in Chrome / Gemini auto
  browse sirf tumhare Chrome me chalte hain, Telegram bot me nahi.
- **GUI control ab hai (v1.1, neeche dekho)** — agent screen dekh kar
  click/type kar sakta hai. Par ye dheera hai aur kabhi galat click bhi
  kar sakta hai — isliye khatarnak click se pehle tumse puchega.
- Kuch bhi **pay karne ki zaroorat nahi** is v1.1 ke liye — sab free raasta hai.

---

## Pehle se kya ho chuka hai (tumhe kuch nahi karna)

- ✅ `agy` (Antigravity CLI) tumhare PC par installed hai, mxo82061@gmail.com
  se signed in hai — **free weekly quota**, Gemini 4 Hydrogen model.
- ✅ Claude Code tumhare PC par installed hai — **par chalega sirf Pro
  (₹1,999/month) par.** Free plan par sign-in par ruk jata hai. Install
  karna free tha, use karna nahi. (5 Dec wale plan me ye galat likha tha
  ki Free par chal jayega — ab sahi jaankari ye hai.)
- ✅ Telegram bot **@ApnaTimeAayega740_bot** aur PWA
  (https://ram-assistant-bot.onrender.com/app/) live hain — ye **alag**
  hain, chat/tools ke liye. PC bridge **alag bot** hoga (neeche Step 3).
- ✅ Is pack me sab kuch ban chuka hai: Gemini installer, PC bridge,
  tests. Bas neeche wale steps karne hain.
- ✅ **GUI control v1.1 (naya):** `gui-agent-install.bat` + `pc-bridge/gui.py`
  + 47 tests pass (18 purane + 29 naye). agent-desktop se screen control.

## PC par kya karna hai — order me

### Step 0 — Files PC par lao
`ram-assistant-app` folder apne PC par copy karo (USB / Google Drive /
WhatsApp se bhej kar download karo — jo easy lage). **Agar folder pehle
se PC par hai to ye naya version dobara copy karo** — `gui.py` aur
`gui-agent-install.bat` naye hain.

### Step 1 — Gemini CLI install karo (optional, backup ke liye)
`gemini-cli-install.bat` par **double-click** karo.
- Pehle Node.js check karega (na ho to winget se install karega).
- Phir Gemini CLI install karega aur `gemini --version` se check karega.
- **Yaad rakho:** Gemini CLI ko **free AI Studio key** chahiye —
  aistudio.google.com → "Get API key" → Google sign-in. Bina key ke ye
  jawab nahi dega. Free key = **250 requests/day, Flash model only.**
  Purana "1,000 free requests/day" offer **18 June 2026 ko band ho gaya.**
- Installer ke end me puchega — key hai to wahi paste kar do, wo tumhare
  PC par save ho jayegi (kahin bheji nahi jati). Key na ho to "n" likho,
  baad me bana lena.

### Step 2 — Python check (bridge ke liye)
Bridge ko Python chahiye. `pc-bridge/start-bridge.bat` pehli baar chalane
par Python na mile to winget se install karne ki koshish karega. Agar
winget fail ho to python.org khul jayega — wahan install karte waqt
**"Add python.exe to PATH" tick karna**, phir dobara double-click karo.

### Step 3 — Telegram bot banao (phone se, 2 minute)
1. Telegram kholo → search `@BotFather` → `/newbot` bhejo.
2. Bot ka naam do (jaise "Ram PC Bridge"), phir username do (jaise
   `ram_pc_bridge_bot`) — end me `bot` hona chahiye.
3. BotFather ek **token** dega (jaise `1234567890:AbCd...`).
   **Ye token kisi ko mat bhejo, chat me mat likho** — sirf apne PC par
   Step 4 me paste karna hai.

### Step 4 — Bridge config bharo (PC par)
1. `pc-bridge` folder me `config.example.json` ko **copy** karke
   `config.json` naam do.
2. `config.json` ko Notepad me kholo, `PASTE_YOUR_BOT_TOKEN_HERE` ki jagah
   Step 3 wala token paste karo. Baaki kuch mat badlo.
   - `owner_id` pehle se tumhara hai (5802852969) — sirf tum control kar paoge.
   - `runner` pehle se `agy` hai — free wala, sahi hai.
   - Gemini use karna ho to `gemini_api_key` me apni AI Studio key bharo
     (ya Step 1 me save ki ho to zaroorat nahi).
3. File save karo. **Ye file kabhi kisi ko mat bhejo, GitHub par mat dalo.**

### Step 5 — Bridge chalao
`pc-bridge/start-bridge.bat` par **double-click** karo.
- Window khuli rehni chahiye — band karte hi bridge band.
- Telegram par apne naye bot ko `/start` bhejo. Jawab aaye to ho gaya!

### Step 6 — PC ko jaaga rakho
Windows: Settings → System → Power & battery → Sleep → **"Never"**
(jab plugged in ho). Laptop ka dhakkan khula rakho.

### Step 7 — GUI control install karo (screen control ke liye, naya v1.1)
`gui-agent-install.bat` par **double-click** karo.
- Pehle Node.js check karega (na ho to winget se install karega).
- Phir **agent-desktop** install karega (Vercel, FREE, open-source) —
  ye bridge ko screen dekhne + click/type karne ki taakat deta hai.
  Isme koi AI model nahi hota, GPU nahi chahiye, paid key nahi chahiye.
- Phir puchega **UI-TARS Desktop** install karna hai ya nahi — ye alag
  app hai, khud PC par haath se chalane ke liye. Bridge ko iski
  zaroorat **nahi** hai. Agar haan kaho to install ho jayega, par uska
  dimaag (model) alag se lagana padega:
  - FREE raasta: openrouter.ai par free account + key banao, app ke
    Settings → VLM Settings me provider "OpenAI-compatible", Base URL
    `https://openrouter.ai/api/v1`, model `qwen/qwen2.5-vl-72b-instruct:free`
    dalo. Free models ki limit hoti hai (~50 request/day) aur dheere hote hain.
  - Bina model ke UI-TARS kuch nahi karega — sirf install karna kaafi nahi.
- **GUI kaam ke liye screen UNLOCKED honi chahiye.** Screen lock ho ya
  PC soya ho to agent kuch nahi dekh payega. Bridge ko hamesha apne
  logged-in session me double-click se chalao — Windows service ki
  tarah mat chalao, warna screen dikhegi hi nahi.

---

## GUI control kaise use karna hai (phone se)

Pehle bridge chal raha hona chahiye (Step 5), aur Step 7 install hua ho.

- `/screen` — PC ki screen ki photo Telegram par aayegi. Pehle ye try karo.
- `/apps` — khuli apps ki list.
- `/ui` — screen ke buttons/fields ki list, har ek ke saath ek ref
  (jaise `@s1:e5`). `/ui notepad` — sirf Notepad app ki list.
- `/click @s1:e5` — list wale button par click. **Pehle /ui chalao,**
  usi list ka ref do — purana ref dobara kaam nahi karega.
- `/type @s1:e4 hello` — field me text bharo.
- `/press return` — keyboard key dabao (return, escape, tab, lctrl+s...).
- `/launch notepad` — app kholo.
- `/gui notepad kholo aur hello likho` — agent khud screen dekh kar
  kaam karega: snapshot → sochna → click/type → dobara snapshot...
  Max **8 steps**, har step 30–120 second lag sakta hai. Kaam pura ho
  to "Ho gaya" aayega, na ho to batayega kyun ruka.
- **Khatarnak click** (Delete / Pay / Buy / Checkout...) se pehle phone
  par **Haan / Nahi** ke button aayenge — bina tumhari haan ke click
  nahi hoga. Paise/health wale kaam GUI se **kabhi unsupervised mat
  karwana** — screen par khud dekhte raho.

## Kaise use karna hai (phone se)

- Bot ko message likho, jaise: `mere blog ke liye 5 title likho` ya
  `stickman video 10 ka script likho` → PC par `agy` chalega, jawab aayega.
- `/status` — kya chal raha hai, kaunsa runner installed hai.
- `/use gemini` — Gemini CLI par switch karo (key chahiye).
  `/use claude` — Claude Code par (sirf Pro hone par).
  `/use agy` — wapas free wale par.
- **Khatarnak kaam** (file delete, deploy, force-push...) se pehle phone par
  **Haan / Nahi** ke button aayenge — bina tumhari haan ke nahi hoga.

## Har hisse ki limit — ek jagah

| Cheez | Limit |
|---|---|
| `agy` (free) | Weekly quota, Google ne number publish nahi kiya; khatam ho to agle week tak wait |
| Gemini CLI (free key) | 250 requests/day, Flash model only |
| Claude Code | Free plan par NAHI chalta; Pro ₹1,999/mo (annual) ya ₹2,399/mo (monthly) |
| Bridge | PC on + bridge window khuli honi chahiye; ek task ek baar me; max 10 min/task |
| GUI control (v1.1) | PC on + screen UNLOCKED + bridge logged-in session me; max 8 steps/task, har step 30–120 sec; free dimaag (agy/Gemini) dheera hai; kabhi galat click ho sakta hai — khatarnak click par approval mangta hai; kuch apps (games, canvas wale) ka UI tree khaali ho sakta hai |
| Browser agent | Bot ke andar nahi; Chrome me alag se (Gemini auto browse = AI Plus ₹399/mo; Claude in Chrome = Pro se) |
| Ram Assistant bot / PWA | Alag cheez hai — chat/tools ke liye, PC control nahi karta |

## PC task queue bot/PWA me kyun nahi joda?

Soch kar **jaan-bujh kar nahi joda.** Render par chalne wale bot se tumhare
PC tak task pahunchane ke liye beech me ek server ya GitHub token chahiye
hota — naya secret, naya kharcha, naya risk. Isliye bridge **apna alag
Telegram bot** hai (5 Dec wale plan ka tareeka): seedha phone → PC, koi
beech wala server nahi, koi naya secret nahi.

## Agar kuch na chale

- **"gemini command nahi mila"** — installer dobara double-click karo.
- **"Python nahi mila"** — python.org se install karo, PATH tick karke.
- **"config.json NAHI mila"** — Step 4 dobara karo, naam exact `config.json` ho.
- **"token nahi bhara"** — config.json me token paste kiya ya nahi, check karo.
- **Bot jawab nahi de raha** — PC on hai? Bridge wali window khuli hai?
  Internet chal raha hai? `/status` dobara bhejo.
- **"agy quota khatam"** — free weekly quota hai; `/use gemini` se backup
  try karo ya agle week tak wait karo.
- **"/screen par 'agent-desktop nahi mila'"** — Step 7 dobara chalao.
  Agar `agent-desktop-windows` mila to config.json me `gui_command`
  ko `"agent-desktop-windows"` kar do.
- **"/ui par 'screen padh nahi paya'"** — screen lock to nahi hai?
  PC unlocked karo, bridge window khuli rakho, dobara try karo.
- **"/gui adhoora ruk gaya"** — max 8 steps ho gaye ya runner ko
  element nahi mila. Chhota task bhejo (ek kaam ek baar me), ya
  `/screen` se khud dekh kar `/click` se haath se karo.
- Upar wali laal lines ka **screenshot Muse ko bhej do** — exact bata dunga.

## Files (is pack me)

- `gemini-cli-install.bat` — Gemini CLI double-click installer
- `gui-agent-install.bat` — GUI control (agent-desktop + UI-TARS) installer
- `gui-agents-research.md` — kaunsa GUI agent kyun chuna, poori research
- `pc-bridge/bridge.py` — bridge ka code (Python stdlib only)
- `pc-bridge/gui.py` — GUI control ka code (agent-desktop driver)
- `pc-bridge/start-bridge.bat` — bridge double-click launcher
- `pc-bridge/config.example.json` — config sample (placeholders only)
- `pc-bridge/README.md` — bridge ki detail
- `pc-bridge/tests/test_bridge.py` — 18 unit tests
- `pc-bridge/tests/test_gui.py` — 29 unit tests (GUI)
- `SETUP.md` — ye guide
