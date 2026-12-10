@echo off
REM ============================================================
REM  GUI Agent Install - PC ki screen control ke liye
REM  PowerShell ki zaroorat NAHI hai. Bas DOUBLE-CLICK karo.
REM  Banaya: Muse (Ram ke liye) - 10 Dec 2026
REM ============================================================
title GUI Agent Install - double-click setup
echo.
echo  ============================================
echo   GUI control install ho raha hai...
echo   (PowerShell nahi chahiye - ye cmd me chalta hai)
echo  ============================================
echo.
echo  YE KYA INSTALL KAREGA:
echo   1. agent-desktop (Vercel, FREE, open-source) -
echo      PC bridge ko screen dekhne + click/type karne
echo      ki taakat deta hai. Isme koi AI model NAHI hota -
echo      dimaag wahi agy/Gemini hota hai jo bridge me hai.
echo      GPU nahi chahiye, paid key nahi chahiye.
echo   2. UI-TARS Desktop (ByteDance, FREE, open-source) -
echo      alag app hai, khud PC par haath se chalane ke liye.
echo      Iska dimaag alag se lagta hai (neeche Step 4 dekho).
echo.
pause

REM ---------- Step 1: Node.js check ----------
echo --- Step 1: Node.js check kar raha hoon ---
node --version 2>nul
if %errorlevel%==0 (
  echo Node.js pehle se installed hai.
  goto :have_node
)

echo Node.js nahi mila. winget se install kar raha hoon...
echo (Agar winget na ho to browser me Node.js page khul jayega.)
winget install OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
if %errorlevel%==0 (
  echo Node.js install ho gaya. Path set kar raha hoon...
  set "PATH=%PATH%;C:\Program Files\nodejs"
  node --version 2>nul
  if %errorlevel%==0 goto :have_node
  echo Node.js install to ho gaya, par is window me nahi dikh raha.
  echo Is file ko band karke DOBARA double-click karo.
  pause
  exit /b 0
)

echo.
echo winget se install nahi ho paya.
echo Browser me Node.js download page khol raha hoon.
echo Wahan LTS wala .msi download karo, double-click se install karo,
echo phir ye file DOBARA chalao.
start https://nodejs.org/en/download
pause
exit /b 1

:have_node
echo.
REM ---------- Step 2: agent-desktop install ----------
echo --- Step 2: agent-desktop install kar raha hoon ---
call npm install -g agent-desktop
if %errorlevel% neq 0 (
  echo.
  echo Install me error aaya. Upar wali laal lines ka screenshot
  echo Muse ko bhej do - exact bata dunga kya karna hai.
  pause
  exit /b 1
)

echo.
REM ---------- Step 3: agent-desktop check ----------
echo --- Step 3: agent-desktop check kar raha hoon ---
call agent-desktop --version
if %errorlevel%==0 goto :have_ad
call agent-desktop-windows --version
if %errorlevel%==0 (
  echo.
  echo agent-desktop-windows mila (agent-desktop naam se nahi).
  echo config.json me "gui_command" ko "agent-desktop-windows"
  echo kar dena, phir bridge dobara chalao.
  goto :have_ad
)
echo.
echo agent-desktop command nahi mila. Is file ko band karke
echo DOBARA double-click karo - dusri baar me mil jayega.
pause
exit /b 1

:have_ad
echo.
call agent-desktop status
echo.
echo ============================================
echo  agent-desktop HO GAYA!
echo ============================================
echo.

REM ---------- Step 4: UI-TARS Desktop (optional) ----------
echo --- Step 4 (optional): UI-TARS Desktop install ---
echo  Ye alag app hai - PC par khud haath se chalane ke liye.
echo  Bridge ko iski zaroorat NAHI hai. Na chahiye to ye
echo  window band kar sakte ho.
echo.
set /p WANT_TARS=UI-TARS Desktop install karna hai? (y/n):
if /i not "%WANT_TARS%"=="y" goto :done

winget install ByteDance.UI-TARS --accept-source-agreements --accept-package-agreements
if %errorlevel% neq 0 (
  echo.
  echo winget se nahi ho paya. GitHub releases page khol raha hoon -
  echo wahan se UI-TARS-Desktop-Setup-*.exe download karke
  echo double-click se install karo.
  start https://github.com/bytedance/UI-TARS-desktop/releases
  goto :done
)

echo.
echo UI-TARS Desktop install ho gaya.
echo.
echo  ISKA DIMAAG (MODEL) KAISE LAGAYE - ZAROORI:
echo   - App kholo - Settings - VLM Settings me jao.
echo   - FREE raasta: OpenRouter par free account banao
echo     (openrouter.ai), key banao, aur "OpenAI-compatible"
echo     provider me Base URL https://openrouter.ai/api/v1
echo     aur model qwen/qwen2.5-vl-72b-instruct:free dalo.
echo     Free models ki limit hoti hai (lagbhag 50 request/day),
echo     aur wo dheere hote hain.
echo   - Local model (bina key ke) ke liye achha GPU chahiye -
echo     tumhare PC par shayad nahi hoga, isliye pehle
echo     OpenRouter wala raasta try karo.
echo   - Bina model ke ye app kuch nahi karega - sirf
echo     install karna kaafi nahi hai.

:done
echo.
echo ============================================
echo  HO GAYA!
echo ============================================
echo.
echo  Ab ye karo:
echo   1. pc-bridge/start-bridge.bat double-click karo.
echo   2. Telegram par apne bridge bot ko /screen bhejo -
echo      PC ki screen ki photo aani chahiye.
echo   3. /gui notepad kholo - agent khud screen dekh kar
echo      kaam karega (max 8 steps, har step 30-120 sec).
echo.
echo  Yaad rakho: GUI kaam ke liye PC on + screen UNLOCKED
echo  honi chahiye. Screen lock ho to agent kuch nahi dekh payega.
echo.
pause
