# xtool

Description: xtool — free open-source tool (github.com/xtool-org/xtool, MIT, ~14,000 stars) jo Mac ke bina Linux ya Windows (WSL) se iPhone apps build, sign aur install karta hai — `xtool new` + `xtool dev`, free Apple ID se bhi chalta hai.

When to use: jab Ram kahe "Mac ke bina iPhone app banao", "apni app iPhone par test karo", "xtool kaise use karein" ya Ram Assistant ka iPhone version banana ho.

Instructions:
1. xtool (github.com/xtool-org/xtool, MIT licence, free, v1.24.0 Oct 2026) ek cross-platform Xcode replacement hai — Linux, Windows (WSL) ya macOS se SwiftPM packages ko iOS apps me build karta hai, sign karta hai aur asli iPhone par install karta hai. Mac kharidne ki zaroorat nahi.
2. Setup: `xtool new` se naya app project banao, `xtool dev` se iPhone par chalao. Setup ke liye chahiye: Swift 6.4 toolchain, usbmuxd/USBIPD (iPhone ko Linux/WSL se jodne ke liye) aur ek baar ~12 GB ka Xcode.xip download (download karna hai, kholna nahi).
3. Free Apple ID se bhi build/install hota hai — lekin sachchai ye hai: free ID se sideload ki hui apps **7 din me expire** ho jati hain (max 3 apps, no push notifications). App Store par publish karne ke liye abhi bhi Apple Developer Program chahiye ($99/year).
4. Sachchai (Ram ko ye zaroor batana): password-login mode private Apple APIs use karta hai — xtool ke apne docs kehte hain ki login ke liye **spare Apple ID** use karo, apna main Apple ID mat do. Setup bhaari hai (12 GB download + USB passthrough) — ye dev/test ka rasta hai, publish ka nahi.
5. Ram ke liye seedha use: Ram Assistant app ya FoneClaw jaisi apni app ka iPhone version apne Windows PC (WSL) se build aur test karo — bina Mac ke. Pehle ek chhota test app banao, phir asli app par jao.
6. Koi key/secret/password is bot me ya chat me mat bhejo. Apple ID password kabhi chat me mat likho.
