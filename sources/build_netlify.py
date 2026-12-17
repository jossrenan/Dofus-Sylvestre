"""Fabrique le dossier à déposer sur Netlify : site-netlify/ (exclu de git).

Contenu : le site (index.html), la page « Voix des PNJ », sa fiche personnages.json et ses voix maison (voix/),
et _headers (pas d'indexation par les moteurs de recherche, en-têtes de sécurité).
Les images du jeu ne sont pas copiées : la page en ligne les lit chez DofusDB.
Lancer après sources/build_site.py.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site-netlify"

HEADERS = """/*
  X-Robots-Tag: noindex, nofollow
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  X-Frame-Options: DENY

/prototype-ocr/personnages.json
  Cache-Control: no-cache
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "prototype-ocr").mkdir(parents=True)
    site = (ROOT / "Site_lore_Dofus_Sylvestre.html").read_text(encoding="utf-8")
    site = site.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    (OUT / "index.html").write_text(site, encoding="utf-8", newline="\n")
    for f in ("index.html", "personnages.json"):
        shutil.copy2(ROOT / "prototype-ocr" / f, OUT / "prototype-ocr" / f)
    shutil.copytree(ROOT / "prototype-ocr" / "voix", OUT / "prototype-ocr" / "voix")  # voix entraînées par le projet
    (OUT / "_headers").write_text(HEADERS, encoding="utf-8", newline="\n")
    n = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"{n} fichiers dans {OUT} : glissez ce dossier sur https://app.netlify.com/drop")


if __name__ == "__main__":
    main()
