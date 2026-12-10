# review-workflow

Description: /review workflow — bot ya Claude Code ne jo code banaya, use ship karne se pehle 3-step check: second-model review, integration test, security checklist.

When to use: jab Ram poochhe "/review karo", "code check karo", "ship karne se pehle check karo" ya koi bhi code live karne se pehle.

Instructions:
1. Step 1 — Second-model review: code ko ek FRESH context/dusre model se review karwao. Golden rule: "AI ko apna homework khud grade mat karne do" — jisne code likha, usi se review mat karwao.
2. Step 2 — Integration test: unit tests se zyada integration test karo — poora user journey chalakar dekho (jaise bot ka /start se /pdf tak ka flow). Chhote functions sahi hona kaafi nahi — poora flow chalna chahiye.
3. Step 3 — Security checklist: (a) koi API key/token/password code me to nahi; (b) permissions sahi hain ya zyada khuli hain; (c) user data kahin leak to nahi ho raha (logs, URLs, files).
4. Tool: Greptile — AI code-review agent, free Starter tier (ek developer ke liye).
5. Teeno steps pass ho tabhi ship karo. Koi step fail ho to pehle fix karo, phir dobara review karo.
