# GUI Agents Research — Ram ke PC ke liye free raasta (10 Dec 2026)

Ram ka rule: assistant ko **poora computer control** chahiye — sirf
terminal nahi, screen bhi: app kholna, click/type karna, browser aur
doosra software chalana. Ye research usi ka jawab hai. Sab kuch live
sources se verify kiya gaya hai, guess nahi.

## Faisla (ek line me)

**Bridge me: agent-desktop (Vercel).** Free, open-source, Windows par
chalta hai, CLI se drive hota hai, na GPU chahiye, na paid key, na
vision model — kyunki wo screenshot se nahi, OS ke accessibility tree
se UI padhta hai. Dimaag bridge ka free runner (agy / Gemini free key)
hota hai.

**PC par haath se chalane ke liye (optional): UI-TARS Desktop.**
Free app hai, par uska dimaag alag se lagta hai — free OpenRouter
`:free` vision model se chal sakta hai (limit ke saath), ya GPU wala
local model chahiye. Bridge se drive **nahi** hota, isliye ye sirf
backup hai.

## Comparison table

| Agent | Free? | Windows? | GPU chahiye? | Brain (model) ka kharcha | Bridge (Telegram) se drive hota hai? | Faisla |
|---|---|---|---|---|---|---|
| **agent-desktop (Vercel)** | ✅ Apache-2.0 | ✅ 10 1809+ x64/ARM64 | ❌ Nahi | Koi model andar nahi — dimaag bahar ka (agy/Gemini free) | ✅ Haan — CLI, JSON in/out | **CHUNA — bridge ka GUI driver** |
| **UI-TARS Desktop (ByteDance)** | ✅ Apache-2.0 | ✅ .exe installer | Local model ke liye haan | HF / VolcEngine / OpenAI / Anthropic / OpenAI-compatible — sab paid, sirf OpenRouter `:free` ya local Ollama free | ❌ Nahi — apni khud ki app/UI hai | Backup — haath se chalane ke liye |
| **Agent S (Simular)** | ✅ Apache-2.0 | ✅ .exe installer v0.3.18 | Local Ollama model ke liye haan | Local Ollama (GPU) ya Simular cloud API | ❌ Nahi — apni khud ki desktop app hai | Backup — par model ka kharcha/GPU |
| **Open Interpreter --os** | ✅ AGPL-3.0 | ✅ (pip) | Nahi | Vision LLM key chahiye — Claude/GPT-4o paid; local Ollama vision "unreliable" | ⚠️ Partial — terminal interactive hai, Telegram se drive karna mushkil; OS mode experimental | Nahi chuna — free brain nahi |
| **OmniParser V2 (Microsoft)** | ✅ CC-BY/MIT | ⚠️ Conda + CUDA + Docker/VM | ✅ Haan (CUDA) | Sirf parser hai — dimaag ke liye alag vision LLM key chahiye | ❌ Nahi — ye sirf screen padhta hai, agent nahi | Nahi chuna — parser hai, agent nahi |
| **OS-Copilot** | ✅ (research) | ⚠️ | Haan (local VLM) | Local VLM ya paid API | ❌ Nahi — research project | Nahi chuna |
| **V-Agent** | ✅ Apache-2.0 | ✅ Windows app | Local GGUF models ke liye GPU/RAM | Local models ya OpenAI/Claude/OpenRouter API | ❌ Nahi — apni app hai; source build ke liye Rust+Node chahiye | Nahi chuna — build bhari hai |

## Jo FREE me NAHI chalta (imaandaari se)

- **Anthropic Computer Use** — paid API chahiye, free tier nahi.
- **OpenAI Operator / ChatGPT agent** — paid plan chahiye.
- **Claude in Chrome** — Pro (₹1,999/mo) se, Free par nahi.
- **Gemini auto browse** — Google AI Plus (₹399/mo) se.
- **Claude Code CLI** — Pro ya paid credits (pehle hi verify hai).
- **Koi bhi "free Claude/GPT API" ka daava** — jhooth hai. Free raaste
  sirf ye hain: Gemini AI Studio key (250 req/day), Groq/OpenRouter
  free tier, Pollinations, Puter, local Ollama (GPU chahiye).

## agent-desktop — verify kiye gaye facts (10 Dec 2026)

- GitHub: vercel-labs/agent-desktop — Apache-2.0, ~28,700 stars,
  Feb 2026 se active, 53 releases. Is VM me install karke verify kiya:
  `npm install -g agent-desktop` → version **1.4.1**.
- Install: `npm install -g agent-desktop` (native binaries x64/ARM64
  included). Windows: 10 1809+, UI Automation API.
- Commands (sab `--help` se verify kiye): `snapshot`, `screenshot`,
  `click`, `type`, `press`, `launch`, `list-apps`, `list-windows`,
  `close-app`, `status`, `mouse-click`, `find`, `get`, `is` + 40 aur.
  Har command ek JSON envelope deta hai (`ok` + `data` ya `error`).
- Kaam karne ka tareeka: `snapshot --app X -i` → tree JSON, har element
  ka ref (`@sid:e5`) → `click @sid:e5` → dobara snapshot se verify karo.
  Refs sirf usi snapshot ke hote hain; UI badle to naya snapshot lo.
- Headless by default: ref actions accessibility API se hote hain, bina
  mouse hilaye. `--headed` se physical input milta hai.
- MCP server bhi hai (`agent-desktop mcp`) — future ke liye.
- Is VM me `status`/`snapshot`/`list-apps` chalaye — error envelope bhi
  verify kiya (headless VM me D-Bus/display nahi hai, isliye
  `PERM_DENIED`/`PLATFORM_NOT_SUPPORTED` aaya — ye expected hai; real
  Windows desktop par ye errors nahi aayenge).
- Limit: apps jinka accessibility tree khaali hota hai (kuch games,
  canvas-based UIs) unme elements nahi dikhenge. Screenshot + pixel
  click (`mouse-click --xy` + `--headed`) uska workaround hai — v1 me
  nahi banaya, future option hai (pyautogui + Gemini vision bhi ek
  raasta hai, par agent-desktop pehle).

## UI-TARS Desktop — verify kiye gaye facts

- GitHub: bytedance/UI-TARS-desktop — Apache-2.0, ~39,000 stars.
  Latest release 0.2.4 (Aug 2025) — updates slow ho gaye hain.
- Windows installer: `UI-TARS-Desktop-Setup-x.x.x.exe`, winget ID
  `ByteDance.UI-TARS` (`winget install --id ByteDance.UI-TARS -e`).
- Model providers: Hugging Face, VolcEngine Ark, OpenAI, Anthropic,
  OpenAI-compatible. Free raasta: OpenAI-compatible endpoint par
  OpenRouter `:free` vision model (jaise `qwen/qwen2.5-vl-72b-instruct:free`,
  ~50 request/day free, dheera) ya local Ollama (GPU chahiye).
- Bridge se drive nahi hota — apni window me task likh kar chalana
  padta hai. Isliye ye backup hai, main raasta nahi.

## Agent S — verify kiye gaye facts

- GitHub: simular-ai/Agent-S — Apache-2.0, ~13,100 stars.
  Windows installer v0.3.18: `AgentS-Windows-x64-Setup-v0.3.18.exe`.
- Apni desktop app hai (chat UI) — Telegram bridge se drive nahi hoti.
  Model: local Ollama (GPU) ya Simular cloud API.
- Developer library `gui-agents` (pip) hai, par usko bhi vision model
  chahiye. Isliye backup se zyada nahi.

## Open Interpreter --os — kyun nahi

- Free (AGPL-3.0), `pip install open-interpreter`, `interpreter --os`.
  Windows par chalta hai, screenshots + clicks karta hai.
- Par: dimaag ke liye vision LLM key chahiye — Claude/GPT-4o paid;
  local Ollama vision "technically possible but unreliable".
  OS mode experimental hai. Windows shell ke liye PowerShell use karta
  hai — Ram ke PC par PowerShell kaam nahi karta. Isliye nahi chuna.

## OmniParser — kyun nahi

- Microsoft ka screen parser (YOLOv8 detection + Florence-2 captioning),
  CC-BY-4.0 / MIT weights, ~25,700 stars. Free hai.
- Par: ye **parser** hai, agent nahi — sirf screenshot se clickable
  elements nikalta hai. Chalane ke liye conda + CUDA GPU + model
  weights + alag vision LLM key chahiye. OmniTool ko Windows 11 VM +
  Docker chahiye. Ram ke PC ke liye bhari hai.

## Kya banaya gaya (v1.1)

- `gui-agent-install.bat` — double-click installer: Node.js check →
  `npm install -g agent-desktop` → verify → optional UI-TARS (winget).
- `pc-bridge/gui.py` — agent-desktop driver: snapshot (tree flatten +
  text render), screenshot, click/type/press/launch/close/list-apps,
  khatarnak element check, runner ke JSON action ka parser, /gui prompt.
- `pc-bridge/bridge.py` v1.1 — naye commands: `/screen /apps /ui
  /click /type /press /launch /gui`. /gui loop: max 8 steps, har step
  snapshot → runner → action → execute. Khatarnak click (Delete/Pay/
  Buy...) par approval mangta hai, approve par loop continue hota hai.
  `send_photo` (multipart, stdlib only) screenshot bhejne ke liye.
- `pc-bridge/config.example.json` — `gui_command`, `gui_max_steps` naye.
- `pc-bridge/tests/test_gui.py` — 29 naye tests.
- `SETUP.md` — Step 7 (GUI install) + GUI use guide + limits.
- `pc-bridge/README.md` — GUI section.

## Kya test hua / kya nahi

- **Test hua (is VM me):** agent-desktop 1.4.1 install + `--help` sab
  commands ka + error envelope ka shape; 47 unit tests pass (18 purane
  + 29 naye) — fake exec_fn/runner se, koi real GUI nahi.
- **Test NAHI hua (real Windows PC chahiye):** agent-desktop ka asli
  Windows desktop par snapshot/click, `gui-agent-install.bat` ka
  double-click run, UI-TARS install + OpenRouter model setup, /gui loop
  ka end-to-end run kisi real app par, screenshot ka Telegram par aana.
  Ye sab Ram ke PC par pehli baar me check karna hoga.

## Ram ke PC par steps (kram me)

1. Naya `ram-assistant-app` folder PC par copy karo.
2. `gui-agent-install.bat` double-click karo.
3. `pc-bridge/start-bridge.bat` double-click karo.
4. Telegram bot par `/screen` bhejo — screen ki photo aani chahiye.
5. `/gui notepad kholo` — pehla chhota GUI task try karo.
6. UI-TARS (optional) — sirf haath se chalane ke liye, Step 7 dekho.
