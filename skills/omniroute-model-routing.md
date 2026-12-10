# omniroute-model-routing

Description: OmniRoute — Claude Code ki usage limit aate hi beech kaam me dusre model par switch kar deta hai; apni provider keys se route karta hai, fallback deta hai, local port 20128 par chalta hai; Anthropic ki infinite usage nahi banata.

When to use: jab Ram poochhe "Claude Code ki limit khatam ho to kya karein", "ek model se dusre model par kaise switch karein", "OmniRoute kya hai" ya Claude Code ko apni free keys se chalana ho.

Instructions:
1. OmniRoute ek asli open-source MIT gateway hai (~70k GitHub stars) — install: `npm install -g omniroute`, phir local port 20128 par chalta hai; Claude Code ko iske through dusre providers (apni keys se) par route karo.
2. Kaam ye karta hai: jab ek provider/model ki quota khatam ho jaye, to beech kaam me hi agle provider par switch kar deta hai — kaam rukta nahi.
3. Sachchai (Ram ko ye zaroor batana): ye Anthropic ki INFINITE usage nahi banata — fallback sirf un providers par kaam karta hai jinhe tumne apni key se khud connect kiya hai; bina key ke kuch nahi milega.
4. Apni free keys (Gemini free, NVIDIA NIM free, Groq) se connect karo — paid keys ki zaroorat nahi, bas free-tier limits ke andar chalega.
5. Koi key/secret is bot me ya chat me mat bhejo — keys sirf apne PC par OmniRoute ki settings me dalo.
