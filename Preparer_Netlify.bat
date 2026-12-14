@echo off
chcp 65001 >nul
cd /d "%~dp0"
python sources\build_site.py && python sources\build_netlify.py
if errorlevel 1 (echo. & echo La fabrication a echoue. & pause & exit /b 1)
echo.
echo Glissez le dossier site-netlify sur la page Netlify qui va s'ouvrir.
start "" "https://app.netlify.com/drop"
explorer "%~dp0site-netlify"
pause
