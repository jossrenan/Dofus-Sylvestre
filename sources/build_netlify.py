"""Fabrique le dossier du site en ligne : site-netlify/ (exclu de git). Publié sur GitHub Pages par
.github/workflows/pages.yml (Netlify n'est plus utilisé ; _headers et _redirects ne servent qu'à Netlify).

Contenu : la page « Voix des PNJ » en page d'accueil (index.html), ses fiches personnages.json et pnj.tsv et ses voix
maison (voix/), le site du lore sous lore/, _redirects (anciennes adresses /prototype-ocr/ vers l'accueil),
sw.js (le site s'ouvre sans connexion après une première visite) et _headers (pas d'indexation par les moteurs de recherche, en-têtes de sécurité).
Les images du jeu ne sont pas copiées : la page en ligne les lit chez DofusDB.
Lancer après sources/build_site.py.
"""

import re
import json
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

/personnages.json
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


MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")


def with_date(html):
    """Date de mise à jour (celle de la construction, donc de la publication) en fin de pied de page."""
    t = time.localtime()
    mention = (f' <span class="maj">Mis à jour le <time datetime="{time.strftime("%Y-%m-%d", t)}">'
               f'{t.tm_mday} {MOIS[t.tm_mon - 1]} {t.tm_year}</time>.</span></div></footer>')
    return html.replace("</div></footer>", mention, 1)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "lore").mkdir(parents=True)
    # Accueil : la page des voix (l'outil principal du site). Ses liens vers le lore passent à lore/.
    page = (ROOT / "prototype-ocr" / "index.html").read_text(encoding="utf-8")
    page = page.replace("../Site_lore_Dofus_Sylvestre.html", "lore/")
    page = page.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    (OUT / "index.html").write_text(with_sw(with_date(page), "./"), encoding="utf-8", newline="\n")
    for f in ("personnages.json", "pnj.tsv"):           # pnj.tsv : fiche de tous les PNJ (tts-server/fiche_pnj.py)
        shutil.copy2(ROOT / "prototype-ocr" / f, OUT / f)
    # Le lore, sous lore/ : ses liens vers la page des voix pointent vers l'accueil.
    site = (ROOT / "Site_lore_Dofus_Sylvestre.html").read_text(encoding="utf-8")
    site = site.replace('<meta name="viewport"', '<meta name="robots" content="noindex, nofollow">\n<meta name="viewport"', 1)
    site = site.replace('href="prototype-ocr/"', 'href="../"')
    (OUT / "lore" / "index.html").write_text(with_sw(with_date(site), "../"), encoding="utf-8", newline="\n")
    # Fiches des personnages (carte du lore) pour la page des voix : qui parle, sans spoiler.
    m = re.search(r"const FICHES=(\{.*?\}\});", site, re.S)
    fiches = json.loads(re.sub(r'([{,]\s*)(q|t|ch|img|fan):', r'\1"\2":', m.group(1)))
    for k in ("Le héros", "Médoroziam"):   # le héros n'est pas un PNJ ; l'image de Médoroziam dévoile le Dark Vlad
        fiches.pop(k, None)
    (OUT / "fiches.json").write_text(json.dumps(fiches, ensure_ascii=False), encoding="utf-8", newline="\n")
    # Anciennes adresses (favoris, liens partagés) : redirigées vers l'accueil.
    (OUT / "_redirects").write_text("/prototype-ocr/*  /:splat  301\n", encoding="utf-8", newline="\n")
    # GitHub Pages n'a pas de redirections : une petite page renvoie vers l'accueil.
    (OUT / "prototype-ocr").mkdir()
    (OUT / "prototype-ocr" / "index.html").write_text(
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'
        '<meta http-equiv="refresh" content="0; url=../"><title>Voix des PNJ de Dofus</title></head>'
        '<body><a href="../">La page des voix a déménagé : cliquez ici.</a></body></html>\n', encoding="utf-8", newline="\n")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")   # GitHub Pages : servir les fichiers tels quels
    sw = (ROOT / "sources" / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", time.strftime("%Y%m%d%H%M%S"))
    (OUT / "sw.js").write_text(sw, encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "prototype-ocr" / "voix", OUT / "voix")  # voix entraînées par le projet
    shutil.copytree(ROOT / "prototype-ocr" / "lib", OUT / "lib")    # bibliothèques et polices hébergées (aucun CDN)
    (OUT / "_headers").write_text(HEADERS, encoding="utf-8", newline="\n")
    n = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"{n} fichiers dans {OUT}")


if __name__ == "__main__":
    main()
