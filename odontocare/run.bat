@echo off
cd /d "%~dp0"

docker compose up -d --build
timeout /t 2 /nobreak >nul

python client-tkinter\client.py
exit


