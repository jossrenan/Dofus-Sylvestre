# Voix v2 : lancer, mettre en pause, reprendre, voir où on en est. Rien n'est perdu à la pause :
# la génération reprend à la phrase suivante, l'entraînement reprend de sa dernière sauvegarde (toutes les ~20 min).
#
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 lancer     (ou reprendre : même chose)
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 pause
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 etat
#   powershell -ExecutionPolicy Bypass -File entrainement-voix\voix-v2.ps1 suivi     (fenêtre qui se met à jour, avec
#                                                                                   les temps restants ; ouverte au lancement)
#
# Le travail tourne en arrière-plan, fenêtre réduite, en priorité basse (le PC reste utilisable pour des choses
# légères). Pour jouer ou pour une visio : « pause », puis « reprendre » après. La mise en veille et le déplacement
# de l'ordinateur ne gênent pas (tout s'arrête et repart au réveil) ; avant d'éteindre, faire « pause ».
param([ValidateSet("lancer", "reprendre", "pause", "etat", "suivi")][string]$Action = "etat")

$Ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$Projet = Split-Path -Parent $Ici
$Bash = "C:\Program Files\Git\usr\bin\bash.exe"
$Journal = Join-Path $Ici "v2.log"
$Runs = "C:\Users\Josselin\Documents\voix-entrainement\runs\groupe-v2"
$Voix = "javert fr-07 fr-35 fr-11 fr-10 fr-29 fr-23 fr-26 fr-32 fr-20 fr-21 fr-06 fr-19 fr-04".Split(" ")

# Minutes gardées d'une voix, et celles gardées ces 30 dernières minutes (date des fichiers wav) pour la vitesse.
function Get-Minutes($v, $depuis) {
    $f = Join-Path $Ici "donnees\v2\$v\durees.tsv"; $tout = 0.0; $recent = 0.0
    if (-not (Test-Path $f)) { return @(0, 0) }
    foreach ($l in Get-Content $f) {
        $c = $l -split "`t"; $s = [double]$c[1]; $tout += $s
        $w = Join-Path $Ici "donnees\v2\$v\wav\$($c[0]).wav"
        if ($depuis -and (Test-Path $w) -and (Get-Item $w).LastWriteTime -gt $depuis) { $recent += $s }
    }
    return @(($tout / 60), ($recent / 60))
}
function Format-Duree([double]$h) { if ($h -ge 24) { "{0} j {1} h" -f [math]::Floor($h / 24), [math]::Round($h % 24) } else { "{0} h {1:00}" -f [math]::Floor($h), [math]::Round(($h % 1) * 60) } }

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
        if (Get-ProcessusV2) {
            Write-Output "Voix v2 lancée en arrière-plan, priorité basse. Journal : $Journal"
            Start-Process powershell -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $Ici 'voix-v2.ps1')`"", "suivi"
        }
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
    "suivi" {
        # Une voix inconnue prend environ 6 h (mesuré le 24/12) ; la vitesse de la voix en cours est mesurée sur 30 min.
        while ($true) {
            $tourne = [bool](Get-ProcessusV2); $lignes = @(); $enCours = $null; $restantes = 0; $finies = 0
            foreach ($v in $Voix) {
                $m = Get-Minutes $v ((Get-Date).AddMinutes(-30))
                if ($m[0] -ge 90) { $finies++; $lignes += ("  {0,-7} fini" -f $v); continue }
                if (-not $enCours -and ($m[0] -gt 0 -or $finies -eq $lignes.Count)) {
                    $enCours = $v; $n = [math]::Round($m[0] / 90 * 30)
                    $barre = ("#" * $n) + ("." * (30 - $n))
                    $reste = if ($tourne -and $m[1] -gt 0.2) { "fin de la voix dans " + (Format-Duree((90 - $m[0]) / ($m[1] * 2))) } else { "vitesse : calcul…" }
                    $lignes += ("> {0,-7} [{1}] {2,4:N1} / 90 min   {3}" -f $v, $barre, $m[0], $reste)
                    $hVoix = if ($tourne -and $m[1] -gt 0.2) { (90 - $m[0]) / ($m[1] * 2) } else { 6 * (90 - $m[0]) / 90 }
                } else { $restantes++; $lignes += ("  {0,-7} à faire" -f $v) }
            }
            Clear-Host
            Write-Output ("Voix v2 — " + $(if ($tourne) { "en cours" } else { "EN PAUSE (voix-v2.ps1 reprendre)" }) + "   " + (Get-Date -Format "dd/MM HH:mm"))
            Write-Output ""; $lignes | ForEach-Object { Write-Output $_ }; Write-Output ""
            if ($enCours) {
                $h = $hVoix + 6 * $restantes
                Write-Output ("Génération : $finies / $($Voix.Count) voix, environ " + (Format-Duree $h) + " de calcul restantes (pauses non comptées)")
                Write-Output "Puis entraînement : 2 à 3 jours sur la carte graphique, lancé tout seul."
                $Host.UI.RawUI.WindowTitle = "Voix v2 : $enCours $([math]::Round((Get-Minutes $enCours $null)[0]))/90 min, génération ~$(Format-Duree $h)" + $(if (-not $tourne) { " (pause)" } else { "" })
            } else {
                $e = Join-Path $Runs "entrainement.log"; $ep = "?"
                if (Test-Path $e) { $d = Select-String -Path $e -Pattern "Epoch (\d+)" -AllMatches | Select-Object -Last 1; if ($d) { $ep = $d.Matches[-1].Groups[1].Value } }
                Write-Output ("Génération finie. Entraînement : époque $ep sur 50, environ 1 h 45 par époque.")
                $Host.UI.RawUI.WindowTitle = "Voix v2 : entraînement, époque $ep / 50" + $(if (-not $tourne) { " (pause)" } else { "" })
            }
            Write-Output ""; Write-Output "Mis à jour toutes les 30 s. Fermer cette fenêtre n'arrête pas le travail."
            Start-Sleep 30
        }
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
