# Ram PC Bridge — Telegram se PC control

Phone par Telegram bot ko message bhejo → PC par `agy` (Antigravity CLI,
FREE) chalega → jawab wapas Telegram par aayega. Ye bridge **tumhare PC par**
chalta hai; PC band hote hi bridge band.

## Isme kya hai

| File | Kaam |
|---|---|
| `bridge.py` | Bridge ka code — Python standard library only, koi pip install nahi |
| `gui.py` | GUI control — agent-desktop driver (snapshot/click/type/screenshot) + /gui loop |
| `start-bridge.bat` | Double-click launcher (Python check + bridge start) |
| `config.example.json` | Config ka sample — sirf placeholders, koi asli secret nahi |
| `config.json` | **Tum khud banate ho** — BotFather token isme, sirf tumhare PC par |
| `tests/test_bridge.py` | 18 unit tests (Telegram + runner dono fake) |
| `tests/test_gui.py` | 29 unit tests (GUI driver + /gui loop, sab fake) |

## GUI control (v1.1) — phone se screen control

agent-desktop (Vercel, free, Apache-2.0) PC ki screen ka accessibility
tree padhta hai aur click/type karta hai. Dimaag bridge ka runner hota
hai (agy free / Gemini free key) — agent-desktop me koi model nahi hota,
isliye na GPU chahiye, na paid key.

- `/screen` — screen ki photo
- `/apps` — khuli apps
- `/ui [app]` — buttons/fields ki list (ref ke saath)
- `/click @sid:e5` — ref par click (pehle `/ui` chalao)
- `/type @sid:e5 text` — field me text bharo
- `/press return` — keyboard key
- `/launch notepad` — app kholo
- `/gui <kaam>` — agent khud screen dekh kar kaam kare (max 8 steps)

Install: `../gui-agent-install.bat` double-click karo. Screen UNLOCKED
honi chahiye, aur bridge tumhare logged-in session me chal raha hona
chahiye. Khatarnak click (Delete/Pay/Buy...) se pehle approval mangta hai.
Detail: `../SETUP.md` Step 7 aur `../gui-agents-research.md`.

## Runner — kaunsa AI PC par kaam karega

1. **`agy` (default, FREE)** — Antigravity CLI, pehle se installed hai aur
   mxo82061@gmail.com se signed in hai. Free weekly quota (Google ne number
   publish nahi kiya). Headless mode: `agy -p "tumhara task"`.
2. **`claude` (fallback)** — Claude Code. **SIRF tab kaam karega jab Claude
   Pro ho (₹1,999/month annual / ₹2,399/month monthly).** Free plan par
   sign-in par ruk jata hai — install karna free tha, chalana nahi.
3. **`gemini` (fallback)** — Gemini CLI. FREE AI Studio key chahiye
   (250 requests/day, Flash model only). Key bina ye jawab nahi dega.
   Purana "1,000 free requests/day, Google sign-in" offer **18 June 2026 ko
   band ho gaya** — us par bharosa mat karo.

Telegram par `/use agy`, `/use claude` ya `/use gemini` likh kar runner
badal sakte ho.

## Commands (Telegram par bot ko)

- Bas message likho → task PC par chalega
- `/status` — PC + runner ki haalat, kaunsa runner installed hai
- `/use agy|claude|gemini` — runner badlo
- `/cancel` — pending approval radd karo
- `/help` — madad

## Safety — ye sab built-in hai

- **Owner lock:** sirf Telegram ID `5802852969` (Ram) se baat karta hai.
  Koi aur message bheje to ignore karta hai, jawab bhi nahi deta.
- **Approval:** delete / format / deploy / force-push / shutdown jaise
  khatarnak kaam se pehle Telegram par **Approve / Deny** ke button aate
  hain. Bina tumhari haan ke kuch nahi chalega.
- **Token:** sirf `config.json` me, jo sirf tumhare PC par rehta hai.
  Kabhi chat me, GitHub par, kisi ko mat bhejo.
- **Timeout:** har task max 10 minute (config me `timeout_seconds`).
- **Ek kaam ek baar me:** bridge ek ke baad ek task chalata hai.

## Setup (detail ke liye `../SETUP.md` dekho)

1. BotFather se naya bot banao, token lo.
2. `config.example.json` ko copy karke `config.json` banao, token bharo.
3. `start-bridge.bat` par double-click karo. Bas.

## Tests

```bash
python -m unittest discover -s tests -v
```

18 tests — owner lock, approval flow (approve/deny/non-owner),
runner commands, destructive patterns, chunking, config loading.
Sab Telegram API aur runner ko fake karke chalte hain — koi network,
koi token, koi asli `agy` run nahi hota.

`tests/test_gui.py` me 29 aur tests hain (GUI driver + /gui loop):
agent-desktop ke JSON envelope, snapshot flattening, khatarnak element
check, action parsing, /gui loop (click → done, max steps, approval par
rukna + approve par continue), photo bhejna, config ke GUI keys.
Total: **47 tests**.

## Kya ye nahi kar sakta (imaandaari se)

- **Browser extension nahi chala sakta.** Claude in Chrome / Gemini auto
  browse tumhare Chrome me chalte hain, bot ke andar nahi. Bridge GUI
  control se Chrome khol kar click kar sakta hai (jaise Playwright MCP),
  par wo dheera aur kam reliable hai.
- **PC band/soya hua ho to kuch nahi.** Sleep "Never" rakho jab plugged in ho.
- **Screen lock ho to GUI kaam nahi karega.** GUI control ke liye screen
  unlocked honi chahiye.
- **Ye Muse ka clone nahi hai.** Ye ek bridge hai — tumhara message PC ke
  agent tak pahunchata hai aur jawab wapas lata hai. Memory, planning aur
  Muse jaisi samajh isme nahi hai.
- **Paise/health wale kaam unsupervised mat karwana.** Agent ko payment ya
  login wale kaam bina dekhe mat do.
