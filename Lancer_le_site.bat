@echo off
rem Ouvre le site (lore + voix des PNJ) ; demarre d'abord les serveurs s'ils ne tournent pas.
cd /d "%~dp0"
wscript "%~dp0Demarrer_les_serveurs.vbs"
timeout /t 2 /nobreak >nul
start "" http://localhost:8000/Site_lore_Dofus_Sylvestre.html
