@echo off
echo Starting SIH25022 AI-Powered Train Traffic Control Backend...
echo.
cd /d "%~dp0"
python backend\controllers\decision_support.py
pause
