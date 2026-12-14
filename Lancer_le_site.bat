@echo off
rem Lance le site (lore + voix des PNJ) et le serveur de voix, puis ouvre le navigateur.
cd /d "%~dp0"
start "Serveur de voix" /min tts-server\.venv\Scripts\python.exe tts-server\server.py
start "Site" /min python -m http.server 8000 --bind 127.0.0.1
timeout /t 2 /nobreak >nul
start "" http://localhost:8000/Site_lore_Dofus_Sylvestre.html
