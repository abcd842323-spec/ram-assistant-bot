# install-any-github-skill

Description: Kisi bhi GitHub repo se skill Claude me install karo — clone karo, ZIP banao, Claude me upload karo (Plugins → Add → Upload plugin, paid plan; ya Customize → Skills, kisi bhi plan par). Pehle SKILL.md padho aur SkillSpector se scan karo.

When to use: jab Ram kahe "GitHub wali skill Claude me kaise daalein", "is repo ki skill install karo", "ZIP se plugin upload karo" ya koi reel/guide GitHub skill ki taraf ishara kare.

Instructions:
1. Repo dhoondho: GitHub repo ka URL lo (jaise cathrynlavery/diagram-design — yehi repo reel me demo hua tha). `git clone <repo-url>` se terminal me clone karo.
2. ZIP banao: agar repo me `scripts/build-claude-skill-zip.py` jaisi script hai to `python scripts/build-claude-skill-zip.py` chalao (ye `dist/<naam>-claude-skill.zip` banati hai). Nahi hai to skill folder ko khud dobara ZIP kar do (folder ke andar SKILL.md hona chahiye).
3. Upload karo: Claude kholo → Plugins → Add → Upload plugin → ZIP upload karo. **Sachchai:** plugin upload ke liye paid Claude plan chahiye (Pro/Max/Ultra/Team/Enterprise). Free plan par ho to dusra rasta use karo: Customize → Skills → wahi ZIP upload karo — plain Skills upload kisi bhi plan par chalta hai.
4. SAFETY — upload karne se PEHLE ye do kaam zaroor karo (Anthropic user-uploaded skills ko review nahi karta):
   - SKILL.md poora padho aur licence check karo — skill kya karegi, kya permissions mangti hai.
   - Unknown skill ko **SkillSpector** (#36 wali skill) se scan karo — Snyk ko Feb 2026 ke scan me ~4,000 skills me 76 malicious mile the. Shak ho to install mat karo.
5. Koi key/secret is bot me ya chat me mat bhejo. Skill install karne ke liye DM/comment karne ki zaroorat nahi — repo public hai to seedha clone karo.
