# Voix v2 : lancer, mettre en pause, reprendre, voir où on en est. Rien n'est perdu à la pause :
# la génération reprend à la phrase suivante, l'entraînement reprend de sa dernière sauvegarde (toutes les ~20 min).
#
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 lancer     (ou reprendre : même chose)
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 pause
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 etat
#
# Le travail tourne en arrière-plan, fenêtre réduite, en priorité basse (le PC reste utilisable pour des choses
# légères). Pour jouer ou pour une visio : « pause », puis « reprendre » après. La mise en veille et le déplacement
# de l'ordinateur ne gênent pas (tout s'arrête et repart au réveil) ; avant d'éteindre, faire « pause ».
param([ValidateSet("lancer", "reprendre", "pause", "etat")][string]$Action = "etat")

$Ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$Projet = Split-Path -Parent $Ici
$Bash = "C:\Program Files\Git\usr\bin\bash.exe"
$Journal = Join-Path $Ici "v2.log"
$Runs = "C:\Users\Josselin\Documents\voix-entrainement\runs\groupe-v2"
$Voix = "javert fr-07 fr-35 fr-11 fr-10 fr-29 fr-23 fr-26 fr-32 fr-20 fr-21 fr-06 fr-19 fr-04".Split(" ")

function Get-ProcessusV2 {
    Get-CimInstance Win32_Process | Where-Object {
        $_.CommandLine -and ($_.CommandLine -match "entrainer_groupe_v2\.sh" -or $_.CommandLine -match "generer_v2\.py" -or
            ($_.CommandLine -match "piper_tts\.train" -and $_.CommandLine -match "groupe-v2"))
    }
}

switch ($Action) {
    { $_ -in "lancer", "reprendre" } {
        if (Get-ProcessusV2) { Write-Output "La voix v2 tourne déjà. (« etat » pour voir, « pause » pour arrêter.)"; break }
        # Priorité basse donnée à ce PowerShell : bash et tous les python qu'il lance en héritent.
        (Get-Process -Id $PID).PriorityClass = "BelowNormal"
        $Ligne = "export PATH=/usr/bin:/mingw64/bin:`$PATH; cd '" + ($Projet -replace "\\", "/") + "' && echo === reprise `$(date '+%d/%m %T') >> entrainement-voix/v2.log && " +
            "bash entrainement-voix/entrainer_groupe_v2.sh >> entrainement-voix/v2.log 2>&1"
        Start-Process -FilePath $Bash -ArgumentList "-c", "`"$Ligne`"" -WindowStyle Minimized -WorkingDirectory $Projet
        Start-Sleep 5
        if (Get-ProcessusV2) { Write-Output "Voix v2 lancée en arrière-plan, priorité basse. Journal : $Journal" }
        else { Write-Output "Le lancement a échoué : voir $Journal" }
    }
    "pause" {
        $p = Get-ProcessusV2
        if (-not $p) { Write-Output "Rien ne tourne."; break }
        # bash d'abord (sinon il passerait à l'étape suivante), puis les python.
        $p | Sort-Object { if ($_.Name -match "bash") { 0 } else { 1 } } | ForEach-Object {
            try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {} }
        Start-Sleep 2
        Get-ProcessusV2 | ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {} }
        Add-Content -Path $Journal -Value ("=== pause " + (Get-Date -Format "dd/MM HH:mm:ss")) -Encoding utf8
        Write-Output "En pause. Pour reprendre : voix-v2.ps1 reprendre"
    }
    "etat" {
        Write-Output ($(if (Get-ProcessusV2) { "En cours." } else { "Arrêté (en pause ou fini)." }))
        $fini = 0
        foreach ($v in $Voix) {
            $f = Join-Path $Ici "donnees\v2\$v\durees.tsv"
            $min = 0
            if (Test-Path $f) { $min = ((Get-Content $f | ForEach-Object { [double](($_ -split "`t")[1]) }) | Measure-Object -Sum).Sum / 60 }
            if ($min -ge 90) { $fini++ }
            Write-Output ("  {0,-7} {1,5:N1} / 90 min" -f $v, $min)
        }
        Write-Output "Voix finies : $fini / $($Voix.Count)"
        $e = Join-Path $Runs "entrainement.log"
        if (Test-Path $e) {
            $d = Select-String -Path $e -Pattern "Epoch (\d+)" -AllMatches | Select-Object -Last 1
            if ($d) { Write-Output ("Entraînement : époque " + $d.Matches[-1].Groups[1].Value + " sur 50") }
        }
        if (Test-Path $Journal) { Write-Output "Dernières lignes du journal :"; Get-Content $Journal -Tail 3 }
    }
}
