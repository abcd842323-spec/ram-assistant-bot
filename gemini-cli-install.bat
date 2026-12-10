@echo off
REM ============================================================
REM  Gemini CLI Install - PowerShell ki zaroorat NAHI hai
REM  Bas is file par DOUBLE-CLICK karo. Baaki ye khud karega.
REM  Banaya: Muse (Ram ke liye) - 10 Dec 2026
REM ============================================================
title Gemini CLI Install - double-click setup
echo.
echo  ============================================
echo   Gemini CLI install ho raha hai...
echo   (PowerShell nahi chahiye - ye cmd me chalta hai)
echo  ============================================
echo.
echo  PEHLE EK ZAROORI BAAT SAMAJH LO:
echo   - Gemini CLI FREE hai, par bina API key ke NAHI chalega.
echo   - Key FREE milti hai: aistudio.google.com par jao,
echo     "Get API key" dabao, Google sign-in karo.
echo   - Free key ki limit: 250 requests/day, Flash model only.
echo   - Purana "1,000 free requests/day, Google sign-in" wala
echo     offer 18 June 2026 ko BAND ho gaya hai. Koi purani
echo     video/tutorial ye kahe to wo GALAT hai.
echo   - Key is file me kahin save NAHI hoti - tum khud
echo     apne PC par set karoge (Step 4 dekho).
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
REM ---------- Step 2: Gemini CLI install ----------
echo --- Step 2: Gemini CLI install kar raha hoon ---
call npm install -g @google/gemini-cli
if %errorlevel% neq 0 (
  echo.
  echo Install me error aaya. Upar wali laal lines ka screenshot
  echo Muse ko bhej do - exact bata dunga kya karna hai.
  pause
  exit /b 1
)

echo.
REM ---------- Step 3: Check ----------
echo --- Step 3: Check kar raha hoon ---
call gemini --version
if %errorlevel% neq 0 (
  echo.
  echo gemini command nahi mila. Is file ko band karke
  echo DOBARA double-click karo - dusri baar me mil jayega.
  pause
  exit /b 1
)

echo.
echo ============================================
echo  HO GAYA! Gemini CLI install ho gaya.
echo ============================================
echo.
REM ---------- Step 4 (optional): API key save ----------
echo --- Step 4 (optional): Free AI Studio key save karna ---
echo.
echo  Agar tumhare paas abhi key NAHI hai, to "n" likho -
echo  pehle aistudio.google.com se free key banao, phir
echo  ye file dobara chalao ya neeche wala tareeka use karo.
echo.
set /p HAVE_KEY=Key hai? (y/n):
if /i "%HAVE_KEY%"=="y" (
  echo.
  echo Key yahan paste karo (screen par dikhegi - ye sirf
  echo tumhare apne PC par save hogi, kahin bheji nahi jayegi):
  set /p GEMINI_API_KEY=Key:
  if not "%GEMINI_API_KEY%"=="" (
    setx GEMINI_API_KEY "%GEMINI_API_KEY%"
    echo Key save ho gayi. Nayi cmd window se kaam karegi.
    set "GEMINI_API_KEY=%GEMINI_API_KEY%"
  )
)

echo.
echo  Ab ye karo (nayi cmd window me):
echo   1. gemini
echo   2. Pehli baar auth puchega - "Gemini API key" chuno
echo   3. Test: gemini -p "hello, ek line me jawab do"
echo.
echo  Yaad rakho: free key = 250 requests/day, Flash model only.
echo  Limit khatam ho to agle din tak wait karo, ya agy use karo
echo  (wo pehle se installed hai - free weekly quota).
echo.
pause
