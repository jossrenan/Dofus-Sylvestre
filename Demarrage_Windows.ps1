# Ajoute (ou retire, avec -Retirer) le démarrage des serveurs à l'ouverture de la session Windows.
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\Demarrage_Windows.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\Demarrage_Windows.ps1 -Retirer
param([switch]$Retirer)

$lien = Join-Path ([Environment]::GetFolderPath('Startup')) 'Dofus Sylvestre - serveurs.lnk'
if ($Retirer) {
    if (Test-Path $lien) { Remove-Item $lien; 'Démarrage automatique retiré.' } else { 'Rien à retirer.' }
    return
}
$vbs = Join-Path $PSScriptRoot 'Demarrer_les_serveurs.vbs'
$sc = (New-Object -ComObject WScript.Shell).CreateShortcut($lien)
$sc.TargetPath = Join-Path $env:WINDIR 'System32\wscript.exe'
$sc.Arguments = '"' + $vbs + '"'
$sc.WorkingDirectory = $PSScriptRoot
$sc.Description = 'Serveur de voix et site du Dofus Sylvestre (localhost)'
$sc.Save()
"Démarrage automatique ajouté : $lien"
