@echo off
REM ============================================================
REM  Ram PC Bridge - start karne ke liye DOUBLE-CLICK karo
REM  PowerShell ki zaroorat NAHI hai. Python chahiye.
REM  Banaya: Muse (Ram ke liye) - 10 Dec 2026
REM ============================================================
title Ram PC Bridge - Telegram se PC control
cd /d "%~dp0"
echo.
echo  ============================================
echo   Ram PC Bridge start ho raha hai...
echo  ============================================
echo.

REM ---------- Python check ----------
py --version 2>nul
if %errorlevel%==0 goto :have_py
python --version 2>nul
if %errorlevel%==0 goto :have_py

echo Python nahi mila. winget se install kar raha hoon...
winget install Python.Python.3.12 --accept-source-agreements --accept-package-agreements
if %errorlevel%==0 (
  echo Python install ho gaya. Is file ko band karke
  echo DOBARA double-click karo.
  pause
  exit /b 0
)
echo.
echo winget se install nahi ho paya.
echo Browser me Python download page khol raha hoon.
echo Wahan "Add python.exe to PATH" tick karke install karo,
echo phir ye file DOBARA chalao.
start https://www.python.org/downloads/
pause
exit /b 1

:have_py
REM ---------- config check ----------
if not exist config.json (
  echo.
  echo config.json NAHI mila!
  echo Pehle config.example.json ko copy karke config.json banao
  echo aur usme apna BotFather token bharo. SETUP.md dekho.
  echo.
  pause
  exit /b 1
)

echo Python mil gaya. Bridge chala raha hoon...
echo (Band karne ke liye is window me Ctrl+C dabao.)
echo.
py bridge.py
if %errorlevel% neq 0 (
  echo.
  echo py se nahi chala, python se try kar raha hoon...
  python bridge.py
)
pause
