"""Fabrique le dossier à déposer sur Netlify : site-netlify/ (exclu de git).

Contenu : le site (index.html), la page « Voix des PNJ », ses fiches personnages.json et pnj.tsv et ses voix maison (voix/),
sw.js (le site s'ouvre sans connexion après une première visite) et _headers (pas d'indexation par les moteurs de recherche, en-têtes de sécurité).
Les images du jeu ne sont pas copiées : la page en ligne les lit chez DofusDB.
Lancer après sources/build_site.py.
"""

import shutil
import time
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

/sw.js
  Cache-Control: no-cache
"""

# Inscription du service worker, ajoutée aux deux pages en ligne seulement (pas en local).
SW_SCRIPT = """<script>
if ("serviceWorker" in navigator && location.protocol === "https:")
  navigator.serviceWorker.register("{path}sw.js", {{ scope: "{path}" }}).catch(() => {{}});
</script>
</body>"""


def with_sw(html, path):
    i = html.rfind("</body>")
    return html[:i] + SW_SCRIPT.format(path=path) + html[i + len("</body>"):] if i >= 0 else html


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "prototype-ocr").mkdir(parents=True)
    site = (ROOT / "Site_lore_Dofus_Sylvestre.html").read_text(encoding="utf-8")
    site = site.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    (OUT / "index.html").write_text(with_sw(site, "./"), encoding="utf-8", newline="\n")
    page = (ROOT / "prototype-ocr" / "index.html").read_text(encoding="utf-8")
    (OUT / "prototype-ocr" / "index.html").write_text(with_sw(page, "../"), encoding="utf-8", newline="\n")
    for f in ("personnages.json", "pnj.tsv"):           # pnj.tsv : fiche de tous les PNJ (tts-server/fiche_pnj.py)
        shutil.copy2(ROOT / "prototype-ocr" / f, OUT / "prototype-ocr" / f)
    sw = (ROOT / "sources" / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", time.strftime("%Y%m%d%H%M%S"))
    (OUT / "sw.js").write_text(sw, encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "prototype-ocr" / "voix", OUT / "prototype-ocr" / "voix")  # voix entraînées par le projet
    (OUT / "_headers").write_text(HEADERS, encoding="utf-8", newline="\n")
    n = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"{n} fichiers dans {OUT} : glissez ce dossier sur https://app.netlify.com/drop")


if __name__ == "__main__":
    main()
