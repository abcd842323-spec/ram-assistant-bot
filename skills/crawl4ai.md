# crawl4ai

Description: Crawl4AI — free open-source Python web crawler (GitHub unclecode/crawl4ai, Apache-2.0, ~88K stars) jo kisi bhi public page ko clean LLM-ready Markdown ya JSON me badal deta hai; local chalta hai, core use ke liye koi API key aur koi per-page fee nahi.

When to use: jab Ram poochhe "kisi website ko Markdown me kaise badlun", "competitor ka page ya docs research ke liye kaise nikalu", "free me web scraping kaise karun", "Firecrawl/Apify ka free alternative kya hai" ya kisi page ke saare prices/data JSON me chahiye hon.

Instructions:
1. Crawl4AI (github.com/unclecode/crawl4ai, Apache-2.0) ek free Python crawler hai — `pip install crawl4ai` se install karo, Playwright browser se page kholta hai aur clean Markdown deta hai (headings, tables, code blocks ke saath).
2. Deep crawl: poora section ya site crawl karke har page ka Markdown nikalo; structured extraction se specific data (jaise page ke saare prices) clean JSON me lo.
3. Use Ram ke kaam me: kisi blog, competitor page ya docs site ko Markdown me badal kar Claude/bot research me do; price checks aur SEO comparison ke liye pages ka data nikalo — bina per-page bill ke.
4. Sachchai (Ram ko ye zaroor batana): "paid tools ko harata hai" ye marketing hai — Firecrawl/Apify hosted scale aur anti-bot infrastructure bechte hain, jo local crawler nahi deta. Bade scale par ya bot-protected sites par ye fail ho sakta hai.
5. Rule (kabhi mat todo): sirf public pages crawl karo, aur har site ki terms aur robots.txt ka samman karo — login ke peeche wala content, private data ya block ki gayi site ko crawl mat karo.
6. Koi key/secret is bot me ya chat me mat bhejo; install aur use Ram ke apne PC par hota hai — bot khud crawl nahi karta, sirf guide deta hai.
