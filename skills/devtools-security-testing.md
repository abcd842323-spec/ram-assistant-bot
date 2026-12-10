# devtools-security-testing

Description: Browser DevTools se apni khud ki sites ki debugging aur security jaanch — Network tab, "Copy as cURL", hidden API endpoints dhoondhna. ⚠️ HARD RULE: ONLY on systems Ram owns or has WRITTEN authorisation to test — command injection ya koi exploit sirf apni site/practice lab par; unauthorised testing is illegal.

When to use: jab Ram apni khud ki website/tool/blog debug karna chahe — kya request ja rahi hai, kahan fail ho raha hai, kaun sa API endpoint chhup hai — tabhi. Kisi aur ki site par kabhi nahi.

Instructions:
1. ⚠️ HARD RULE (ye sabse pehle, hamesha): DevTools ki techniques SIRF **Ram ki apni sites** (uske blogs, GitHub Pages tools, Payhip pages) par ya **written permission wale** test par use karo. Kisi aur ki site par request replay karna, endpoints dhoondhna ya input me command inject karna **ILLEGAL hai** (India me IT Act, aur zyada tar deshon me aise hi kanoon hain). Agar Ram kisi aur ki site (jaise LinkedIn) ka test maange, to mana karo aur ye rule samjhao.
2. Legit debugging (yehi is skill ka asli kaam hai): Chrome/Edge me **Inspect → Network tab** kholo — site kya-kya request bhejti hai, sab dikhega. Kisi request par right-click → **"Copy as cURL"** — us request ko terminal se dobara chala sakte ho (cookies ke saath) — apni site ka API debug karne ke liye. **Sources/Network** me site ki JS files padh kar chhupe hue API endpoints dhoondh sakte ho — apni site ke liye.
3. Ram ke liye seedha use: apne tools (PPF Calculator, blog pages) me kya request fail ho rahi hai, kaun si file load nahi ho rahi — DevTools se dekho aur fix karo. Apne Payhip/blog pages ke requests check karo.
4. Sachchai (Ram ko ye zaroor batana): is skill me **command injection ya koi exploit technique nahi sikhayi jati** — wo hissa sirf apni site ya practice lab tak limited hai aur is bot se nahi seekha jayega. Reel me dikhaya gaya injection demo bina authorisation ke tha — use copy mat karo. Ye skill sirf debugging ke liye hai.
5. Koi key/secret/password/cookie is bot me ya chat me mat bhejo — "Copy as cURL" me cookies hoti hain, unhe kisi ko mat bhejo.
