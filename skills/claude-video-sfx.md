# claude-video-sfx

Description: Claude video SFX — Claude ke banaye video ki kharab sound effects fix karo: Earshot (code me 922 sounds), SFXWright (shot list → sound list, sync points ke saath), Openverse API (free licensed recordings, source=freesound + license=cc0 filter). PC par Claude Code + Python chahiye.

When to use: jab Ram kahe "video ki sound effects kharab hain", "Stickman video me sahi sound lagao", "free SFX kahan se laayein", "Earshot/SFXWright/Openverse kaise use karein" ya video ke har shot par sahi sound chahiye ho.

Instructions:
1. Problem: Claude motion graphics/video achha banata hai, lekin uski sound effects (SFX) kharab hoti hain. Fix ke 3 free tools hain — teeno public hain, DM/comment ki zaroorat nahi:
   - **Earshot** (github.com/Leonxlnx/earshot, MIT, ~6K stars) — Claude Code plugin + MCP server; 922 sounds code me likhe hain, missing sounds generate karta hai, local CPU par render karta hai. (Dhyaan: sahi repo Leonxlnx/earshot hai — Facebook par simonw/earshot tag galat hai.)
   - **SFXWright** (github.com/m4bwav/sfxwright, Claude Code plugin) — shot list se sound list banata hai (`sounds.json`), har sound sahi sync point par, picture check ke saath; commands: synth/check/avsync; Python 3.9+ chahiye. (Sahi repo m4bwav/sfxwright hai — andow/sfxwright tag galat hai.)
   - **Openverse API** (api.openverse.org, WordPress ka openly licensed media search) — 5M+ audio files, koi API key nahi chahiye (anonymous: 20 req/min, 200/day). Har file ka licence filter kar sakte ho.
2. Openverse filter (ye zaroor yaad rakhna): zyada tar audio Wikimedia recordings (~40 lakh) + music (~6 lakh) hai — asli SFX sirf Freesound se (~5.8 lakh). Hamesha filter karo: `source=freesound` + `license=cc0`. Licence ka matlab: **CC0** = credit nahi chahiye, **CC BY** = credit dena padega, **CC BY-NC** = commercial use nahi kar sakte (YouTube monetisation wale video me mat use karo).
3. Workflow (Ram ke Stickman/LittleMRhymes video ke liye): pehle SFXWright se shot list → sounds.json banao (har shot par kaun si sound, kis sync point par), phir Earshot se jo sounds missing hain wo code se generate karo, aur real recordings ke liye Openverse (Freesound + CC0 only) se download karo.
4. Sachchai (Ram ko ye zaroor batana): Earshot/SFXWright PC par Claude Code + Python setup mangte hain — ye bot khud nahi chala sakta, sirf guide de sakta hai. Claude Code ke liye Pro plan (₹1,999/month) chahiye. Openverse ka anonymous quota 200/day hai — zyada chahiye to free account banao.
5. Koi key/secret is bot me ya chat me mat bhejo.
