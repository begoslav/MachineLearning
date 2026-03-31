@echo off
title AI Predictor - Kontrola prostredi
echo ==========================================
echo    AI PREDICTOR CEN - SPOUSTECI SKRIPT
echo ==========================================
echo.

REM 1. Kontrola verze Pythonu
echo [1/3] Kontrola verze Pythonu...
python --version
if %errorlevel% neq 0 (
    echo CHYBA: Python neni v tomto PC nainstalovan nebo neni v ceste PATH!
    pause
    exit
)

REM 2. Pokus o instalaci chybejicich knihoven (pro jistotu)
echo.
echo [2/3] Kontrola knihoven (TensorFlow, OpenCV, Pillow)...
echo (Tento krok muze chvili trvat nebo selhat na skolni siti, to je normalni)
python -m pip install --user tensorflow opencv-python pillow numpy >nul 2>&1

REM 3. Spusteni samotne aplikace
echo.
echo [3/3] Spoustim aplikaci app.py...
echo ------------------------------------------
python -3.11 app.py

if %errorlevel% neq 0 (
    echo.
    echo [!] Aplikace skoncila s chybou. 
    echo [!] Pravdepodobne chybi knihovna TensorFlow nebo je spatna verze Pythonu.
)

echo.
echo ------------------------------------------
echo Skript dokoncil praci. 
pause