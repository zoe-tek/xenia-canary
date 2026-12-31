@echo off
setlocal
cd /d "%~dp0"
echo OpenCombas v15 - choose a preset for next launch
echo   1  Performance    1x FSR
echo   2  Balanced       1x FSR + FXAA
echo   3  Quality        2x CAS
echo   4  Ultra          3x
choice /c 1234Q /m "Choose a number or Q to cancel"
if errorlevel 5 exit /b
if errorlevel 4 (echo ultra>Preset.txt) else if errorlevel 3 (echo quality>Preset.txt) else if errorlevel 2 (echo balanced>Preset.txt) else if errorlevel 1 (echo performance>Preset.txt)
