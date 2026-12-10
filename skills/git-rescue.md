# git-rescue

Description: Git rescue — galat commit ya khoya hua kaam wapas lane ke 5 tareeke: stash (adhura kaam side me rakhna), reset vs revert (undo), rebase vs merge (history saaf karna), cherry-pick (ek commit uthana), bisect (bug wala commit dhoondhna) — har ek ke exact commands ke saath.

When to use: jab Ram kahe "galat commit ho gaya", "kaam kho gaya", "wapas kaise laun", "ek commit dusri branch me chahiye", "kab se bug aaya pata nahi" ya bot ke repo (ram-assistant-bot) me Git se kuch gadbad ho jaye.

Instructions:
1. **Stash — adhura kaam side me rakho, branch badlo:** `git stash` (kaam shelve karo), `git stash list` (dekho kya rakha hai), `git stash pop` (wapas lao, stash se hatakar) ya `git stash apply` (wapas lao, stash me bhi rakho). Branch badalne ya pull karne se pehle stash karo, kaam khoega nahi.
2. **Reset vs Revert — undo karna:** `git reset --soft HEAD~1` (last commit hatakar changes staged rakho), `git reset --mixed HEAD~1` (changes unstaged rakho), `git reset --hard HEAD~1` (sab kuch mita do — SAWDHAN: kaam hamesha ke liye jata hai). Reset sirf apni local/unpushed branch par karo. **Pushed/shared branch par hamesha `git revert <commit-hash>` use karo** — ye naya commit banakar purana undo karta hai, history nahi mitaata, isliye dusron ka kaam nahi toot-ta.
3. **Rebase vs Merge — history saaf karna:** `git rebase main` (apne commits ko main ke upar replay karo — clean linear history), `git merge main` (merge commit ke saath jodo). **Kabhi un commits ko rebase mat karo jin par dusre log depend karte hain ya jo push ho chuke hain** — history rewrite se unka kaam toot jata hai. Shared branch par merge karo, apni private branch par rebase theek hai.
4. **Cherry-pick — ek commit uthana:** `git cherry-pick <commit-hash>` — dusri branch ka ek khaas commit apni branch me lagao, poori branch merge kiye bina. Jaise bot ka ek fix main se kisi test branch me chahiye ho.
5. **Bisect — bug wala commit dhoondhna:** `git bisect start`, phir `git bisect bad` (aaj ka kharab commit), `git bisect good <purana-sahi-commit>` — Git khud beech wala commit check karwayega; har baar `good` ya `bad` bolo, aakhir me Git batayega kis commit se bug aaya. Khatam karne ke liye `git bisect reset`.
6. Hamesha pehle `git status` aur `git log --oneline -5` dekho — kya badla hai aur kahan ho, ye jaane bina rescue command mat chalao. `reset --hard` aur force-push se pehle ek baar aur socho.
