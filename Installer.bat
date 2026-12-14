@echo off
rem Installe les voix des PNJ (double-clic). Details dans Installer.ps1.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Installer.ps1" %*
echo.
pause
