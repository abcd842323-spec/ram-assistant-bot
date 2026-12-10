# freellmapi-router

Description: FreeLLMAPI — apne computer par chalne wala free local router (GitHub tashfeenahmed/freellmapi, MIT, ~28K stars) jo 34 providers ke free tiers ko ek endpoint ke peeche jod deta hai; Claude Code ke liye `setup-claude` command aur auto-fallback ke saath.

When to use: jab Ram poochhe "Claude Code free me kaise chalaye", "7 billion free tokens kya hai", "saare free AI models ek jagah kaise use karun", "ek model ki limit khatam ho to kya karein" ya FreeLLMAPI setup karna ho.

Instructions:
1. FreeLLMAPI (github.com/tashfeenahmed/freellmapi, MIT licence) ek self-hosted local router hai — apne PC par install karo; ye 34 providers ke free tiers (ChatGPT, Gemini, GLM, Kimi, Groq, Mistral, Qwen aur aur) ko ek hi endpoint ke peeche la deta hai.
2. Claude Code ke liye `setup-claude` command hai — ek baar setup karo, phir Claude Code isi router se chalta hai.
3. Auto-fallback: jab ek provider/model ki limit khatam ho jaye, router khud agle best model par switch kar deta hai aur note chhodta hai taaki naya model context na khoye.
4. Sachchai (Ram ko ye zaroor batana): ~7.4 billion tokens/month sab free tiers ka JODA hua total hai, kisi ek user ko milne wala grant nahi — har provider ki apni alag cap hoti hai. Isme frontier models nahi hain, aur din ke end me jab daily caps bhar jati hain to quality gir sakti hai.
5. Project khud kehta hai ye personal experimentation/learning ke liye hai, production ke liye nahi — isliye Ram ke kaam ke liye test pehle ek chhote kaam par karo, phir bharosa karo.
6. Live catalog updates paid tier ($19/year) me hain; free install me monthly snapshots milte hain — naya model turant nahi dikhega to ye normal hai.
7. Repo public hai, isliye link ke liye comment karne ki zaroorat nahi — seedha GitHub se lo. Koi key/secret is bot me ya chat me mat bhejo.
