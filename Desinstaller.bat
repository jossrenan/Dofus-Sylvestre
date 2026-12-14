@echo off
rem Arrete les serveurs et retire le demarrage automatique. Supprimez ensuite le dossier.
cd /d "%~dp0"
call "%~dp0Arreter_les_serveurs.bat"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Demarrage_Windows.ps1" -Retirer
echo.
echo Vous pouvez maintenant supprimer ce dossier.
pause
