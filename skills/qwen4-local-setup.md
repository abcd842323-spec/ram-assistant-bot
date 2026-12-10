# qwen4-local-setup

Description: Qwen 4 ko apne PC par free offline chalakar Claude Code me lagane ka tareeka — bina API bill ke AI coding.

When to use: jab Ram poochhe "free AI model PC par kaise chalaye", "Qwen 4 setup karo", "Claude Code free me kaise chalaye" ya offline AI coding ki baat ho.

Instructions:
1. Qwen4-35B-A3B Alibaba ka free open-weight model hai (Apache 2.0, 4 Dec 2026 release) — 1M-token (1,048,576) native context.
2. Pehle Ollama install karo (ollama.com), phir terminal me: `ollama pull qwen4`
3. Direct chalao: `ollama run qwen4`
4. Claude Code me lagao: `ollama launch claude --model qwen4`
5. Sachchai pehle batao: iske liye ~24 GB RAM/GPU aur ~35 GB download chahiye. "No internet" sirf setup ke baad sach hai. "No limits" ka matlab hai koi API bill nahi — ye free Claude subscription nahi hai.
6. Ram ke PC par heavy hai — pehle RAM/disk check karo, phir setup suggest karo.
