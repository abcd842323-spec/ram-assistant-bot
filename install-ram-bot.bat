@echo off
REM ============================================================
REM  Ram Assistant Bot — PC installer (double-click karo)
REM  Python check karta hai, requirements install karta hai,
REM  .env banata hai (token Notepad me bharo), phir bot +
REM  health page (http://127.0.0.1:8000/health) start karta hai.
REM  Tumhe kuch type nahi karna — sirf token ek baar paste karo.
REM ============================================================
setlocal
cd /d "%~dp0"

echo ============================================================
echo  RUKO! Ye file sirf LOCAL BOT TEST ke liye hai.
echo.
echo  Tumhara live bot (@ApnaTimeAayega740_bot) Render par
echo  ALREADY chal raha hai. Use dobara yahan chalane se
echo  live bot kharab ho jayega (dono ek hi token se ladenge).
echo.
echo  PC CONTROL chahiye to: ye window BAND karo aur
echo  setup-one-click.bat par double-click karo. Wahi ek
echo  file sab kuch install karke bridge chala degi.
echo ============================================================
echo.
choice /C YN /M "Phir bhi local bot test karna hai (alag TEST bot ka token chahiye, live wala nahi)? Y/N"
if %errorlevel%==2 exit /b 0
echo.
echo ============================================
echo  Ram Assistant Bot - Setup (LOCAL TEST ONLY)
echo ============================================

REM --- Python dhoondho (py launcher pehle, phir python) ---
set "PY="
where py >nul 2>&1
if %errorlevel%==0 set "PY=py -3"
if "%PY%"=="" (
  where python >nul 2>&1
  if %errorlevel%==0 set "PY=python"
)
if "%PY%"=="" (
  echo Python nahi mila. Winget se install kar raha hoon...
  winget install Python.Python.3.12 --accept-source-agreements --accept-package-agreements
  echo.
  echo Python install ho gaya hoga. Is window ko band karo aur
  echo install-ram-bot.bat par dobara double-click karo.
  pause
  exit /b 0
)

echo Python mil gaya. Requirements install ho rahe hain...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
  echo.
  echo pip install fail ho gaya. Internet check karke dobara chalao.
  pause
  exit /b 1
)

REM --- .env banao (pehli baar) ---
if not exist .env (
  copy .env.example .env >nul
  echo.
  echo .env file ban gayi hai.
  echo Ab Notepad khul raha hai — TELEGRAM_BOT_TOKEN= ke baad
  echo apna BotFather token paste karo, phir Save karke band karo.
  echo (Token @BotFather se /newbot karke milta hai. Token kisi ko
  echo  mat bhejo, chat me mat likho.)
  notepad .env
)

echo.
echo Bot start ho raha hai... (band karne ke liye Ctrl+C dabao)
echo Health page: http://127.0.0.1:8000/health
echo.
set LOCAL_HEALTH=1
%PY% bot.py --local
pause
