"""Mesure, sur des bulles exportées pendant une vraie partie, ce que le choix des voix sait faire.

Pour chaque bulle (fichiers bulles-dofus-*.json rangés dans prototype-ocr/test/captures/) :
  - le nom du PNJ a-t-il été lu ?
  - le PNJ est-il connu des données du jeu, avec quel sexe ?
  - le texte exact du message est-il retrouvé à partir de l'OCR ?
Le bilan dit où l'effort doit porter (étape 6 du plan docs/plan_choix_des_voix.md).

Lancer depuis le dossier du projet :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\mesure.py
"""

import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dofusdb  # noqa: E402

CAPTURES = Path(__file__).parent.parent / "prototype-ocr" / "test" / "captures"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bulles = []
    for f in sorted(CAPTURES.glob("bulles-dofus-*.json")):
        bulles += json.loads(f.read_text(encoding="utf-8"))
    if not bulles:
        print(f"Aucune bulle exportée dans {CAPTURES}.\n"
              "Pendant une partie : « Exporter les bulles lues », puis range le fichier dans ce dossier.")
        return
    c = collections.Counter()
    sexes = collections.Counter()
    for b in bulles:
        nom = b.get("personnage") or ""
        r = dofusdb.identify(nom, b.get("ocr", ""))
        c["bulles"] += 1
        c["nom lu"] += bool(nom)
        c["PNJ connu du jeu"] += bool(r["pnj"])
        c["texte exact retrouvé"] += bool(r["message"])
        if r["pnj"]:
            sexes[r["pnj"]["sexe_detail"]] += 1
        if "erreur" in r:
            c["erreurs réseau"] += 1
    n = c["bulles"]
    print(f"{n} bulles mesurées")
    for k in ("nom lu", "PNJ connu du jeu", "texte exact retrouvé", "erreurs réseau"):
        print(f"  {k:24s} {c[k]:4d}  ({100 * c[k] / n:.0f} %)")
    print("Sexe d'après le jeu :", dict(sexes))


if __name__ == "__main__":
    main()
