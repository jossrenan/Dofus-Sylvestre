@echo off
rem Cree ..\Dofus-Sylvestre.zip a partager (derniere version commitee, sans les voix ni les caches).
cd /d "%~dp0"
git archive --format=zip --prefix=Dofus-Sylvestre/ -o "..\Dofus-Sylvestre.zip" HEAD
if errorlevel 1 (echo Echec : git est-il installe ?) else (echo Paquet cree : %~dp0..\Dofus-Sylvestre.zip)
pause
