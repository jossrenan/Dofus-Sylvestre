"""Réunit les corpus de plusieurs voix (donnees/<voix>/metadata.csv, faits par generer.py) en un seul
corpus à plusieurs voix pour Piper : donnees/<nom>/metadata.csv, lignes « <voix>/wav/<fichier>|<voix>|<texte> ».

    python assembler.py groupe javert charles jane …
    SOURCE=v2 python assembler.py groupe-v2 javert fr-07 …     (corpus v2 : donnees/v2/<voix>/, generer_v2.py)
Les chemins sont relatifs à donnees/ (à passer en --data.audio_dir). Les numéros de voix suivent l'ordre de la liste.
NOMS="fr-07=charles fr-08=estelle" : nom donné à une voix dans le modèle (speaker_id_map), si la page doit garder
l'ancien nom de la place (la page cherche la voix par son nom : un nom absent donne la voix 0 sans erreur).
"""
import os
import sys
from pathlib import Path

ICI = Path(__file__).parent / "donnees"
SOURCE = os.environ.get("SOURCE", "")             # sous-dossier de donnees/ où sont les voix ("" : v1)
# Garde du 25/12 : entrainer_groupe_v2.sh enchaîne seul génération, réunion et entraînement. Les sons d'entraînement
# de la v2 doivent être ceux que la page envoie (outil du navigateur, docs/etude-voix-2026-12-25.md), pas ceux que
# l'entraînement tirerait du texte : la réunion v2 s'arrête donc toujours ici. L'entraînement v2 se lance avec
# entrainer_v2_sons_page.sh (sons de la page, dataset_type phoneme_ids) ; SONS_PAGE=1 ne fait plus passer cette garde
# (avec entrainer_groupe_v2.sh, il lançait l'entraînement sur les sons de l'espeak de Python). La ligne « === pause »
# du journal (sortie de ce script) dit à la fenêtre « suivi » de ne rien relancer.
if SOURCE == "v2":
    import datetime
    print("=== pause " + datetime.datetime.now().strftime("%d/%m %H:%M:%S") + " : génération finie, entraînement retenu. "
          "Le lancer avec : SONS_PAGE=1 bash entrainement-voix/entrainer_v2_sons_page.sh (A_BLANC=1 pour vérifier).", flush=True)
    sys.exit(3)
nom, voix = sys.argv[1], sys.argv[2:]
NOMS = dict(x.split("=", 1) for x in os.environ.get("NOMS", "").split() if "=" in x)
lignes, compte = [], {}
for v in voix:
    meta = ICI / SOURCE / v / "metadata.csv"
    rows = [l.split("|", 1) for l in meta.read_text(encoding="utf-8").splitlines() if "|" in l] if meta.exists() else []
    for wav, texte in rows:
        lignes.append(f"{SOURCE + '/' if SOURCE else ''}{v}/wav/{wav}|{NOMS.get(v, v)}|{texte}")
    compte[v] = len(rows)
out = ICI / nom
out.mkdir(parents=True, exist_ok=True)
(out / "metadata.csv").write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
print(f"{len(lignes)} phrases, {len(voix)} voix -> {out / 'metadata.csv'}")
for v, n in compte.items():
    print(f"  {v} : {n}")
