# graphify

Description: Graphify — free open-source Claude Code plugin (github.com/Graphify-Labs/graphify, Apache-2.0) jo poori codebase ko ek knowledge graph me badal deta hai, jise Claude grep karne ke bajaye query karta hai — bade repo me sahi context, kam tokens.

When to use: jab Ram kahe "bade repo me Claude ko context do", "codebase ka graph banao", "grep ke bajaye query karo" ya Graphify install/use karna ho.

Instructions:
1. Graphify (github.com/Graphify-Labs/graphify, Apache-2.0 licence, free) ek Claude Code plugin hai — ye tumhari codebase ko parse karke ek knowledge graph banata hai (files, functions, calls, dependencies), aur Claude us graph ko query karke sahi jagah ka code dhoondhta hai, poora repo grep kiye bina.
2. Install: Claude Code me plugin install karo (repo ka naam `graphify` dhoondho ya GitHub URL se add karo). Claude Code chalane ke liye Pro plan (₹1,999/month) chahiye — Free plan me CLI nahi chalta.
3. Kaam karne ka tareeqa: pehli baar repo ko index karo (graph banega), phir Claude se poochho — wo graph query karke relevant functions/files nikalta hai. Bade repo (jaise ram-assistant-bot ya koi library) me ye grep se tez aur sasta padta hai.
4. Sachchai (Ram ko ye zaroor batana): pehla index bade repo par time le sakta hai, aur graph ko code badalne par dobara update karna padta hai — stale graph galat jawab de sakta hai. Ye sirf Claude Code (CLI) me chalta hai.
5. Ram ke liye seedha use: Agent Skills + Ponytail ke saath install karo (install order: Agent Skills, Ponytail, Graphify, phir OmniRoute last). Apne bot repo ya kisi bade GitHub repo ko samajhne ke liye use karo.
6. Koi key/secret is bot me ya chat me mat bhejo. Plugin install karne se pehle SkillSpector se scan karna yaad rakhna.
