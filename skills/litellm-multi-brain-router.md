# litellm-multi-brain-router

Description: LiteLLM — open-source AI gateway (GitHub BerriAI/litellm, ~65K stars, YC W23) jo 100+ LLMs ko ek hi OpenAI-format interface se call karne deta hai; provider switch karo bina code badle, virtual keys, spend tracking, guardrails aur load balancing ke saath.

When to use: jab Ram poochhe "saare AI models ek jagah se kaise chalaye", "Gemini se DeepSeek par kaise switch karun", "ek model ki limit khatam ho to fallback kaise lagaye", "AI kharch kaise track karun" ya bot ke multi-brain setup ko ek endpoint me laana ho.

Instructions:
1. LiteLLM (github.com/BerriAI/litellm, MIT licence) ek open-source AI gateway hai — Python SDK + proxy server. Ek hi OpenAI-format endpoint se 100+ LLMs (Gemini, DeepSeek, OpenAI, Anthropic, Groq, Ollama aur aur) call karo, bina har provider ka alag code likhe.
2. Proxy server chalao (`litellm --model <model>` ya config YAML se) — phir bot sirf ek endpoint se baat karta hai; model badalna ho to config me model ka naam badlo, code nahi.
3. Automatic fallback: ek model/provider fail ho ya limit khatam ho to LiteLLM khud agle model par switch kar deta hai — Ram ke bot ke Gemini → Groq → OpenRouter → Pollinations chain ki tarah, par ek jagah se manage hota hai.
4. Virtual keys aur spend tracking: har kaam/user ke liye alag virtual key banao, har model ka kharch alag track karo — pata chalega kaunsa model kitna kha raha hai. Guardrails se galat/unsafe requests roke ja sakte hain, load balancing se load kayi keys/models par bante hain.
5. Sachchai (Ram ko ye zaroor batana): LiteLLM paid models ko FREE nahi banata — har provider (OpenAI, Anthropic, Gemini, DeepSeek) ki apni API key aur billing chahiye hoti hai. Ye sirf access, routing aur cost tracking ko ek jagah laata hai. Free models (Gemini free tier, Groq free, OpenRouter :free) usi tarah free rehte hain, paid models utne hi paid.
6. Ram ke bot ke liye seedha use: multi-brain setup (Gemini/DeepSeek/OpenAI/Anthropic) ko LiteLLM proxy ke peeche lao — ek endpoint, automatic fallback, per-model spend tracking, alag-alag provider code ki zaroorat khatam.
7. Repo public hai, isliye link ke liye comment karne ki zaroorat nahi — seedha GitHub se lo. Koi key/secret is bot me ya chat me mat bhejo.
