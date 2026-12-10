@echo off
REM ============================================================
REM  Ram Assistant - ONE-CLICK SETUP (double-click karo, bas)
REM  Ye file sab kuch khud karegi:
REM    1. Python + Node.js check/install
REM    2. agent-desktop install (GUI control)
REM    3. Tumse ek baar BotFather token mangegi (paste karo)
REM    4. config.json khud banayegi aur bridge start karegi
REM  PowerShell ki zaroorat NAHI hai.
REM  Banaya: Muse (Ram ke liye) - 10 Dec 2026
REM ============================================================
title Ram Assistant - One-Click Setup
cd /d "%~dp0"
echo.
echo  ============================================
echo   Ram Assistant - One-Click Setup
echo   (PC CONTROL ke liye SIRF YE FILE chalao -
echo    install-ram-bot.bat MAT chalao, wo local
echo    bot test ke liye hai aur live bot se ladega)
echo  ============================================
echo.
echo  Tumhe kuch edit nahi karna. Token bhi isi
echo  kaali window me paste karna hai - Notepad
echo  nahi khulega, koi file haath se nahi bharni.
echo.

REM ---------- Python check ----------
py --version >nul 2>&1
if %errorlevel%==0 goto :have_py
python --version >nul 2>&1
if %errorlevel%==0 goto :have_py
echo Python nahi mila. winget se install kar raha hoon...
winget install Python.Python.3.12 --accept-source-agreements --accept-package-agreements
echo.
echo Python install ho gaya (ya install chalu hai).
echo Is window ko band karke ye file DOBARA double-click karo.
pause
exit /b 0
:have_py
echo [1/4] Python mil gaya.

REM ---------- Node.js check ----------
node --version >nul 2>&1
if %errorlevel%==0 goto :have_node
echo Node.js nahi mila. winget se install kar raha hoon...
winget install OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
echo.
echo Node.js install ho gaya (ya install chalu hai).
echo Is window ko band karke ye file DOBARA double-click karo.
pause
exit /b 0
:have_node
echo [2/4] Node.js mil gaya.

REM ---------- agent-desktop (GUI control) ----------
where agent-desktop >nul 2>&1
if %errorlevel%==0 goto :have_agent
echo agent-desktop install kar raha hoon (GUI control ke liye)...
call npm install -g agent-desktop
if %errorlevel% neq 0 (
  echo.
  echo agent-desktop install nahi ho paya.
  echo Internet check karo aur ye file dobara chalao.
  pause
  exit /b 1
)
:have_agent
echo [3/4] agent-desktop taiyaar hai.

REM ---------- BotFather token (ek baar paste karo) ----------
if exist "pc-bridge\config.json" goto :have_config
echo.
echo [4/4] Ab ek cheez tumse chahiye: Telegram bot token.
echo.
echo   Telegram me @BotFather kholo, /newbot bhejo,
echo   naam do (jaise "Ram PC Assistant"), phir jo
echo   token mile use yahan PASTE karo (right-click ^> Paste).
echo.
set /p BOT_TOKEN=Token paste karo aur Enter dabao:
if "%BOT_TOKEN%"=="" (
  echo.
  echo Token khaali hai. Bina token ke bridge nahi chalega.
  echo Token banao aur ye file dobara chalao.
  pause
  exit /b 1
)
echo {"gemini_api_key":"","gui_command":"agent-desktop","gui_max_steps":8,"owner_id":5802852969,"runner":"agy","telegram_bot_token":"%BOT_TOKEN%","timeout_seconds":600,"workdir":""} > "pc-bridge\config.json"
echo config.json ban gaya.
goto :start_bridge
:have_config
echo [4/4] config.json pehle se hai - token dobara nahi mang raha.

:start_bridge
echo.
echo  ============================================
echo   Setup poora! Bridge start ho raha hai...
echo   Is window ko KHULA rehne do.
echo   Telegram bot par /start bhejkar test karo.
echo  ============================================
echo.
call "pc-bridge\start-bridge.bat"
pause
