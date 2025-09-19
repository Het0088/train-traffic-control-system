@echo off
echo ========================================
echo SIH25022: AI-Powered Train Traffic Control
echo Smart India Hackathon 2025
echo ========================================
echo.
echo Starting backend server...
start "Backend Server" cmd /k "cd /d %~dp0 && python backend\controllers\decision_support.py"
timeout /t 3 /nobreak >nul
echo.
echo Starting frontend application...
start "Frontend App" cmd /k "cd /d %~dp0 && npm run dev"
timeout /t 2 /nobreak >nul
echo.
echo System starting up...
echo Backend: http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Press any key to run demo script...
pause >nul
echo.
echo Running automated demo...
python demo_script.py
echo.
echo Demo completed! Press any key to exit...
pause >nul
