@echo off
cd /d "%~dp0"
echo ==========================================
echo   Campus Canteen Platform
echo   Keep this window open while using it.
echo ==========================================
echo.
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:8000"
"D:\PyTorch\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
echo.
echo Server stopped. Press any key to close.
pause >nul