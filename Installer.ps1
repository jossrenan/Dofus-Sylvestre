# Installe tout ce qu'il faut pour les voix des PNJ, en une fois (Windows 10 ou 11).
# Lancé par Installer.bat. Relançable sans risque : ce qui est déjà installé est gardé.
#   -SansDemarrageAuto : ne pas proposer le démarrage avec Windows
#   -SansLancement     : ne pas ouvrir le site à la fin
param([switch]$SansDemarrageAuto, [switch]$SansLancement)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # téléchargements bien plus rapides sous PowerShell 5
Set-Location $PSScriptRoot
$journal = Join-Path $PSScriptRoot 'installation.log'
Start-Transcript -Path $journal -Force | Out-Null

function Etape($n, $texte) { Write-Host "`n[$n/6] $texte" -ForegroundColor Yellow }
function Ok($texte) { Write-Host "      $texte" -ForegroundColor Green }

try {
    Write-Host 'Installation des voix des PNJ (Dofus Sylvestre)' -ForegroundColor Cyan
    Write-Host 'Comptez 10 à 20 minutes et environ 1,5 Go de téléchargement la première fois.'

    # 1. Python 3.12 -------------------------------------------------------------------------
    Etape 1 'Python 3.12'
    $py = $null
    try { $out = & py -3.12 -c "import sys; print(sys.executable)" 2>$null; if ($LASTEXITCODE -eq 0) { $py = "$out".Trim() } } catch {}
    $local = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
    if (-not $py -and (Test-Path $local)) { $py = $local }
    if (-not $py) {
        Write-Host '      Python 3.12 absent : téléchargement depuis python.org...'
        $exe = Join-Path $env:TEMP 'python-3.12.10-amd64.exe'
        Invoke-WebRequest 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $exe -UseBasicParsing
        $sig = Get-AuthenticodeSignature $exe
        if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Python Software Foundation') {
            throw "Le fichier téléchargé n'est pas signé par la Python Software Foundation : installation annulée."
        }
        Write-Host '      Installation de Python pour votre compte (sans droits administrateur)...'
        Start-Process $exe -ArgumentList '/quiet', 'InstallAllUsers=0', 'PrependPath=0', 'Include_test=0', 'Include_launcher=0' -Wait
        Remove-Item $exe -ErrorAction SilentlyContinue
        if (-not (Test-Path $local)) { throw "Python ne s'est pas installé." }
        $py = $local
    }
    Ok "Python : $py"

    # 2. Environnement Python du projet --------------------------------------------------------
    Etape 2 'Environnement du serveur de voix'
    $vpy = Join-Path $PSScriptRoot 'tts-server\.venv\Scripts\python.exe'
    if (-not (Test-Path $vpy)) { & $py -m venv (Join-Path $PSScriptRoot 'tts-server\.venv'); if ($LASTEXITCODE) { throw 'Création de l''environnement impossible.' } }
    Ok 'Prêt.'

    # 3. Bibliothèques -------------------------------------------------------------------------
    Etape 3 'Bibliothèques des voix (la plus longue étape)'
    & $vpy -m pip install --disable-pip-version-check -q --upgrade pip
    Write-Host '      Téléchargement et installation (5 à 15 minutes) : la fenêtre peut sembler figée, patientez.'
    & $vpy -m pip install --disable-pip-version-check -q -r (Join-Path $PSScriptRoot 'tts-server\requirements.txt')
    if ($LASTEXITCODE) { throw 'Installation des bibliothèques impossible (connexion internet ?).' }
    Ok 'Installées.'

    # 4. Voix françaises Piper -----------------------------------------------------------------
    Etape 4 'Voix françaises Piper (environ 280 Mo)'
    $dir = Join-Path $PSScriptRoot 'tts-server\piper-voices'
    New-Item -ItemType Directory -Force $dir | Out-Null
    $base = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR'
    foreach ($v in 'mls/medium/fr_FR-mls-medium', 'upmc/medium/fr_FR-upmc-medium', 'siwis/medium/fr_FR-siwis-medium', 'gilles/low/fr_FR-gilles-low') {
        foreach ($ext in '.onnx.json', '.onnx') {
            $nom = ($v -split '/')[-1] + $ext
            $dest = Join-Path $dir $nom
            if ((Test-Path $dest) -and (Get-Item $dest).Length -gt 0) { continue }
            Write-Host "      $nom"
            & curl.exe -L --fail --silent --show-error -o "$dest.part" "$base/$v$ext"
            if ($LASTEXITCODE) { throw "Téléchargement de $nom impossible." }
            Move-Item -Force "$dest.part" $dest
        }
    }
    Ok 'Voix présentes.'

    # 5. Modèle Pocket TTS ---------------------------------------------------------------------
    Etape 5 'Modèle de voix Pocket TTS (téléchargé une fois)'
    & $vpy -c "from pocket_tts import TTSModel; TTSModel.load_model(language='french', quantize=True)"
    if ($LASTEXITCODE) { throw 'Chargement du modèle Pocket TTS impossible.' }
    Ok 'Modèle prêt.'

    # 6. Démarrage --------------------------------------------------------------------------------
    Etape 6 'Démarrage'
    if (-not $SansDemarrageAuto) {
        $rep = Read-Host '      Démarrer les voix automatiquement avec Windows ? (O/n)'
        if ($rep -notmatch '^[nN]') { & (Join-Path $PSScriptRoot 'Demarrage_Windows.ps1') | Out-Null; Ok 'Démarrage automatique ajouté.' }
        else { Write-Host '      Sans démarrage automatique : lancez Lancer_le_site.bat avant de jouer.' }
    }
    Write-Host "`nInstallation terminée." -ForegroundColor Cyan
    Write-Host 'Le site va s''ouvrir : allez dans l''onglet « Voix des PNJ » et suivez « Comment faire ».'
    Write-Host 'Le premier démarrage du serveur de voix prend environ une minute.'
    if (-not $SansLancement) { Start-Process (Join-Path $PSScriptRoot 'Lancer_le_site.bat') -WorkingDirectory $PSScriptRoot }
}
catch {
    Write-Host "`nL'installation s'est arrêtée : $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Relancez Installer.bat. Si ça recommence, envoyez le fichier installation.log à la personne qui vous a partagé le projet."
    Stop-Transcript | Out-Null
    exit 1
}
Stop-Transcript | Out-Null
