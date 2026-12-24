"""Construit le site en ligne dans un dossier à part, pour passer le banc sur la page telle qu'elle sera publiée.

Usage (depuis la racine du dépôt) : python outils/banc-bulles/construire.py <dossier>
puis : node outils/banc-bulles/banc.mjs --site <dossier>

Même contenu que site-netlify/ (sources/build_netlify.py), mais dans <dossier>. Rien d'autre n'est écrit : ni
site-netlify/, ni Site_lore_Dofus_Sylvestre.html à la racine (le lore est assemblé en mémoire). Rien n'est publié.
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
if len(sys.argv) != 2:
    sys.exit(__doc__)
sortie = Path(sys.argv[1]).resolve()
interdit = [RACINE / d for d in ("site-netlify", "prototype-ocr", "sources", "outils", "relais", ".github")]
if sortie == RACINE or any(sortie == d or d in sortie.parents for d in interdit):
    sys.exit(f"Dossier refusé : {sortie} (choisis un dossier neuf, par exemple sous tts-server/cache/banc-bulles/).")
sys.path.insert(0, str(RACINE / "sources"))
import build_netlify  # noqa: E402

build_netlify.OUT = sortie
build_netlify.main()
