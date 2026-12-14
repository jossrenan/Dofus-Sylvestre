@echo off
rem Arrete le serveur de voix (port 8765) et le site (port 8000).
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8765,8000 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }"
echo Serveurs arretes.
timeout /t 2 /nobreak >nul
