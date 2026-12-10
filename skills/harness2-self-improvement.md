# harness2-self-improvement

Description: Google ka Harness² pattern — AI agent apni khud ki setup (instructions, memory, tools, skills) ko experience se behtar banata hai.

When to use: jab Ram poochhe "bot khud kaise sudhrega", "agent apne aap kaise seekhe", "Harness kya hai" ya bot ko behtar banane ki baat ho.

Instructions:
1. Harness² Google Cloud AI Research + Northwestern ka open-source research project hai — paper "HARNESS²: Recursive Agent Harnessing for an Open World" (arXiv:2610.14224, 9 Oct 2026), code: github.com/google-research/harness2 (Apache 2.0).
2. Pattern — Propose-Probe-Compose: (a) PROPOSE — agent apni setup me badlav suggest karta hai (instructions, memory, tools, skills); (b) PROBE — badlav ko chhote test par aazmao; (c) COMPOSE — jo kaam kare use setup me jodo.
3. Lessons library: har kaam ke baad ek line lesson likho — "kya kaam kiya, kya fail hua" — aur agli baar pehle lessons padho.
4. Result: ek round me starting setup se 11.5 points tak ka sudhar (WorkBuddy-Bench) report hua.
5. SAAF CHETAVNI: real runs ke liye paid model calls chahiye — free nahi hai. Ye research release hai, Google ka supported product nahi.
6. Ram ke bot par apply karo: har skill seekhne ke baad check karo — skill kaam kar rahi hai ya nahi — aur kaam karne wali cheez ko hi rakho.
