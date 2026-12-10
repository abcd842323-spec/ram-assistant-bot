# muse-video-editing-setup

Description: Muse AI se high-quality video editing karwao — pehle PC par tools setup karo (FFmpeg, Node.js, Remotion/HyperFrames, Three.js, Whisper, Kokoro), phir reference video se frame-by-frame style analysis karwao, use skill file me save karo, aur 10-second test clip se shuru karo.

When to use: jab Ram kahe "Muse se acchi video kaise banwayein", "video editing ka setup karo", "reference video jaisi video banao", "Stickman/LittleMRhymes video ka style fix karo" ya video banane se pehle setup check karna ho.

Instructions:
1. Setup (PC par, ek baar): Muse ko bolo ye tools install aur verify kare — **FFmpeg** (audio/video ko final MP4 me jodta hai), **Node.js** (baaki tools isi par chalte hain), **Remotion ya HyperFrames** (code se text animations/motion graphics), **Three.js** (moving camera ke saath asli 3D), **Whisper** (word-level timings taaki captions/animations audio se sync hon), **Kokoro** (free open-source English voiceover; apni awaaz chahiye to ElevenLabs API — free tier ke baad paid hai).
   - Ram ka setup: ye sab pehle se installed hai (FFmpeg 8.1.2, Node.js, Remotion 4.0.548, HyperFrames, Whisper, Kokoro-82M) — dobara install karne se pehle version check karo (`ffmpeg -version`, `node --version`).
   - Reference videos download karne ke liye **yt-dlp** bhi rakho.
2. Reference video se seekho: ek achha reference video Muse ko do aur frame-by-frame analysis karwao — font kaunsa hai, colours kaise hain, camera kaise move karta hai, har shot kitne second ka hai. Phir Muse se bolo ye saare rules ek **skill file** me likh de — agali baar wo skill padh kar waise hi kaam karega.
3. Test-clip discipline: poora video ek baar me mat banao — pehle sirf **10-second ka test clip** banao, reference ke saath side-by-side compare karo, **ek cheez ek baar me fix karo**, phir agla clip banao. Yehi tareeqa Stickman What If aur LittleMRhymes builds me use karo.
4. Sachchai (Ram ko ye zaroor batana): install step isliye chalta hai kyunki Muse computer par commands chala sakta hai (Muse app/VM me shell hai). Ye bot khud video render nahi kar sakta — ye sirf workflow guide hai; asli render PC par Claude Code + Manim/Remotion se hota hai. ElevenLabs API free tier ke baad paid hai — free route Kokoro hai.
5. Koi key/secret is bot me ya chat me mat bhejo.
