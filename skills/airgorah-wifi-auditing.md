# airgorah-wifi-auditing

Description: Airgorah — free open-source WiFi security auditing app (github.com/martin-olivier/airgorah, MIT, Rust + GTK4, Linux-only) apne khud ke WiFi network ki jaanch ke liye. ⚠️ HARD RULE: ONLY on networks Ram owns or has WRITTEN authorisation to test — never on anyone else's WiFi; unauthorised auditing is illegal.

When to use: jab Ram apne khud ke ghar/dhukaan ke WiFi ki security jaanchna chahe — tabhi, aur sirf apne network par. Kisi aur ke WiFi par kabhi nahi.

Instructions:
1. ⚠️ HARD RULE (ye sabse pehle, hamesha): Airgorah SIRF **Ram ke apne WiFi network** par use karo (uska ghar ya dhukaan ka router) ya **written permission** wale network par. Kisi aur ke WiFi par traffic capture karna, devices dhoondhna, deauth attack karna ya handshake/PMKID capture karna **ILLEGAL hai** — lagbhag har desh me. Agar Ram kisi aur ke network ka test maange, to seedha mana karo aur ye rule samjhao.
2. Airgorah kya hai: github.com/martin-olivier/airgorah (MIT licence, free, 7,592 stars, 16 releases) — Rust + GTK4 GUI app, **Linux-only**, jo paas ke WiFi traffic capture karta hai, connected devices dikhata hai, deauthentication attacks aur handshake/PMKID capture karta hai — wireless password auditing ke liye. Chahiye: monitor-mode/injection-capable WiFi card (aam laptop ka card aksar nahi chalta).
3. Ram ke liye seedha use: asal me **koi use nahi hai** — Ram ke YouTube/blog/bot kaam me iski zaroorat nahi, aur uske paas Linux + special WiFi card bhi nahi hai. Apne ghar ke WiFi ki basic jaanch ke liye ye steps kaafi hain: router me WPA3 on karo (ya WPA2 + mazboot password), WEP kabhi mat use karo, aur router ka default admin password badal do.
4. Sachchai (Ram ko ye zaroor batana): ye ek WiFi password-auditing tool hai — install ya use karne ki recommendation nahi hai; ye skill sirf isliye hai taaki Ram ko pata ho ye tool kya hai aur iski legal limit kya hai. Is skill me deauth/handshake-capture ke commands nahi diye gaye hain.
5. Koi key/secret/password is bot me ya chat me mat bhejo.
