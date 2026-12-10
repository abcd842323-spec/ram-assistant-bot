# claude-code-plugins-safety

Description: Claude Code plugins ki safety list — SkillSpector scan, Ponytail, Agent Reach aur free-model router (NVIDIA NIM).

When to use: jab Ram poochhe "naya skill safe hai ya nahi", "plugin install karne se pehle check karo", "token bachao" ya Claude Code plugins ki baat ho.

Instructions:
1. SkillSpector (NVIDIA, Apache 2.0, github.com/NVIDIA/SkillSpector) — koi bhi nayi Claude Code skill install karne se PEHLE isse scan karo. Ye skills me chhupe malicious instructions dhoondhta hai — iske data ke mutabik 26.1% skills me (lagbhag 4 me se 1) kamzori mili.
2. Ponytail (DietrichGebert/ponytail) — kam code se kaam, token bachata hai. SAAF CHETAVNI: iska "45% fewer tokens" daava badha-chadha kar hai — JetBrains ke independent 80-task test me sirf ~15% kam code aur ~10% kam cost mili. Phir bhi useful hai, bas number par bharosa mat karo.
3. Agent Reach (MIT, github.com/Panniantong/Agent-Reach) — YouTube/Reddit/GitHub/web padhta hai, bina kisi API fees ke.
4. Free-model router — free-claude-code proxy (PyPI, 61 providers, free NVIDIA NIM samet) se Claude Code ko free models par chalao. Details skill: nvidia-nim-free.
5. Rule: pehle SkillSpector scan, phir install. Bina scan ke koi skill mat lagao.
