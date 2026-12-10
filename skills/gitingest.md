# gitingest

Description: Gitingest — kisi bhi public GitHub repo ko ek hi AI-readable text digest me badal do: github.com ki jagah gitingest.com likho, "Copy all" dabao, ChatGPT/Claude me paste karo; ya `pip install gitingest` CLI se. Free, MIT, koi sign-in nahi.

When to use: jab Ram kahe "ye GitHub repo samjha do", "is repo ka code AI ko dikhao", "repo ko AI me paste karun", "repo ka summary chahiye" ya kisi library/skill repo ko Gemini/Claude me paste karke review, seekhna ya dobara banana ho.

Instructions:
1. Sabse aasan tareeka — URL swap: kisi public repo ke URL me `github.com` ki jagah `gitingest.com` likh do (jaise `https://gitingest.com/owner/repo`), page khulega to repo ka poora summary, folder structure aur code ek hi page par milega. "Copy all" dabao, ChatGPT/Claude/Gemini me paste karo, sawal poochho.
2. CLI tareeka: `pip install gitingest` phir `gitingest <repo-url>` — digest local file me ban jata hai. Apne PC par kaam karne ke liye ye tareeka behtar hai.
3. Bade repo ke liye: bahut bade repo chat ki context limit tod dete hain — page par **Exclude box** me woh folder/file patterns likho jo nahi chahiye (jaise tests, docs, node_modules), ya sirf ek subfolder ka URL do. Reel khud yehi kehta hai.
4. Sachchai (Ram ko ye zaroor batana): Gitingest free aur MIT open-source hai (github.com/coderamp-labs/gitingest, ~16K stars), lekin development thanda pad gaya hai — last commit Aug 2025 — service abhi bhi chal rahi hai, par bharosa ek backup plan ke saath rakho. Aur ye sirf **public** repos ke liye hai — apna private code kabhi kisi third-party site par mat dalo.
5. Ram ke kaam ke liye seedha use: kisi bot skill repo ya library ko ek paste me AI ko dikhao — review, samajhna ya dobara banana, bina clone kiye aur bina sign-in ke.
6. Link ke liye comment karne ki zaroorat nahi — gitingest.com seedha khulta hai. Koi key/secret is bot me ya chat me mat bhejo.
