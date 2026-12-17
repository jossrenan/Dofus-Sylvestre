"""Fiche compacte de tous les PNJ pour la page en ligne : prototype-ocr/pnj.tsv.

Une ligne par nom de PNJ (les PNJ homonymes sont réunis, comme dans le serveur local) :
    nom <TAB> sexe <TAB> détail <TAB> nature <TAB> taille <TAB> âge
- sexe : F, M ou vide (inconnu, esprit, objet) ; en minuscule (f, m) quand il n'est pas sûr.
- détail : F femme, M homme, P homme probable (valeur par défaut du jeu), N esprit/objet/créature,
  ? inconnu ; suivi de « ! » quand les PNJ homonymes ne sont pas d'accord.
- nature : h humanoïde, c créature, e esprit ou objet (plusieurs lettres si les homonymes diffèrent).
- taille : en % (vide = 100) ; âge : a âgé, j jeune, vide = le nom ne dit rien.
Seulement les noms et la fiche (sexe, apparence) : aucune réplique du jeu n'est copiée.
Source : index des PNJ de DofusDB gardé par le serveur local (tts-server/cache/index_pnj.json),
construit une fois s'il manque. Lancer : python tts-server/fiche_pnj.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dofusdb  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "prototype-ocr" / "pnj.tsv"
DETAIL = {"femme": "F", "homme": "M", "homme (probable : valeur par défaut possible)": "P",
          "esprit, objet ou créature": "N", "inconnu": "?"}
NATURE = {"humanoïde": "h", "créature": "c", "esprit ou objet": "e"}


def main():
    dofusdb.build_index()
    groups = {}
    for n in dofusdb._index["npcs"]:
        nom = (n.get("name") or {}).get("fr", "").strip()
        if nom:
            groups.setdefault(nom, []).append(n)
    lines = []
    for nom in sorted(groups, key=lambda s: (dofusdb.norm(s), s)):
        p = dofusdb._profile(groups[nom])
        sexe = p["sexe"] if p["sexe_sur"] else p["sexe"].lower()
        detail = DETAIL.get(p["sexe_detail"], "?") + ("!" if p["desaccord"] else "")
        nature = "".join(NATURE[x] for x in p["nature"].split(" / "))
        taille = "" if p["taille"] == 100 else str(p["taille"])
        age = {"âgé": "a", "jeune": "j"}.get(p["age"], "")
        lines.append("\t".join([nom.replace("\t", " "), sexe, detail, nature, taille, age]).rstrip("\t"))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(lines)} PNJ ({len(dofusdb._index['npcs'])} fiches du jeu) -> {OUT} ({OUT.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    main()
