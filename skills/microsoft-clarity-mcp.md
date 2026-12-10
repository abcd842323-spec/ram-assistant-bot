# microsoft-clarity-mcp

Description: Microsoft Clarity (free website analytics) ko uske MCP server se Claude Code se jodna — visitor data padh kar site khud fix kare.

When to use: jab Ram poochhe "site par visitors kya kar rahe hain", "Clarity setup karo", "blog ki problem dhoondho" ya analytics ki baat ho.

Instructions:
1. Microsoft Clarity 100% free hai — koi traffic cap nahi. Session recordings aur heatmaps deta hai (dead clicks, rage clicks, drop-offs dikhte hain).
2. Clarity account banao, apni site (blog/tools site) par tracking code lagao.
3. MCP server jodo — Claude Code me ye command: `claude mcp add clarity -- npx @microsoft/clarity-mcp-server`
4. Phir Claude Code se poochho: "Clarity data padh kar batao visitors kahan atak rahe hain" — wo data padh kar fix suggest karega.
5. Sachchai: Data Export API ki limit hai — 10 requests/day aur sirf 1-3 din ka data. Isliye bade analysis ke liye Clarity dashboard bhi kholo.
6. "ZuOps" naam ka paid platform is reel me promote hua tha — wo creator ka apna paid product hai, use ignore karo. Free tareeka upar wala hi hai.
