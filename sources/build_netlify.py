"""Fabrique le dossier du site en ligne : site-netlify/ (exclu de git). Publié sur GitHub Pages par
.github/workflows/pages.yml. Netlify n'est plus utilisé : GitHub Pages ignore _headers et _redirects (syntaxe Netlify,
gardés sans effet). Ce que ces fichiers faisaient est donc refait dans les pages elles-mêmes : <meta name="robots">
(pas d'indexation), <meta name="referrer" content="no-referrer"> (aucune adresse envoyée aux sites tiers), une page de
redirection pour /prototype-ocr/ et 404.html (page d'erreur en français). Les en-têtes de sécurité (nosniff, DENY) ne
peuvent pas être posés sur GitHub Pages.

Contenu : la page « Voix des PNJ » en page d'accueil (index.html), ses fiches personnages.json et pnj.tsv et ses voix
maison (voix/), le site du lore sous lore/, _redirects (anciennes adresses /prototype-ocr/ vers l'accueil),
sw.js (le site s'ouvre sans connexion après une première visite) et _headers (pas d'indexation par les moteurs de recherche, en-têtes de sécurité).
Les images du jeu ne sont pas copiées : la page en ligne les lit chez DofusDB.
Le lore est assemblé ici comme Site_lore_Dofus_Sylvestre.html (build_site.py), à une différence près : son bandeau de
contact (« Écris-moi un message », vers le formulaire de la page des voix) est gardé quand le relais des retours est
branché (RELAIS non vide dans prototype-ocr/index.html). Sinon, il est retiré avec la place gardée pour lui.
La publication lance sources/build_site.py, puis ce script.
"""

import re
import sys
import json
import shutil
import time
import hashlib
from pathlib import Path

# build_site.py est à côté : son dossier est ajouté au chemin des modules, que Python n'y cherche pas toujours seul
# (Python portable en mode isolé, comme sur ce PC).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_site import assembler, bandeau  # noqa: E402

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

# Remplace _headers (Referrer-Policy) sur GitHub Pages, qui n'applique pas ce fichier.
META_PAGE = '<meta name="robots" content="noindex, nofollow">\n<meta name="referrer" content="no-referrer">\n<meta name="viewport"'

PAGE_404 = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#0e1218">
<title>Page introuvable - Voix des PNJ de Dofus</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0e1218;color:#eee8da;font:18px/1.6 system-ui,sans-serif;padding:24px}
main{max-width:34em}h1{color:#e9b949;font-size:30px;margin:0 0 .4em}a{color:#f7dc8f;font-weight:600}li{margin:.5em 0}</style></head>
<body><main><h1>Page introuvable</h1>
<p>Cette adresse n'existe pas (ou plus). Tu peux repartir d'ici :</p>
<ul><li><a href="/Dofus-Sylvestre/">Les voix des PNJ de Dofus</a> : le jeu lu à voix haute, avec une voix par personnage</li>
<li><a href="/Dofus-Sylvestre/lore/">Le lore du Dofus Sylvestre</a> : l'histoire racontée comme un livre</li></ul>
</main></body></html>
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


def relais_des_retours(page):
    """Adresse du relais des retours, lue dans la page des voix (const RELAIS) : vide tant qu'il n'est pas branché.
    Même règle que la page (ENVOI = HOSTED && RELAIS !== "") : toute valeur non vide compte."""
    m = re.search(r'^const RELAIS = "([^"]*)";', page, re.M)
    if not m:
        raise SystemExit('prototype-ocr/index.html : « const RELAIS = "…"; » introuvable')
    return m.group(1)


def empreinte(dossier):
    """Empreinte courte d'un dossier (chemins et contenus). Pour lib/, c'est le nom du cache des bibliothèques dans
    sw.js : il ne change que si une bibliothèque change, pas à chaque publication (rien à retélécharger)."""
    h = hashlib.sha256()
    for nom, p in sorted((p.relative_to(dossier).as_posix(), p) for p in dossier.rglob("*") if p.is_file()):
        h.update(nom.encode("utf-8") + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()[:12]


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "lore").mkdir(parents=True)
    # Accueil : la page des voix (l'outil principal du site). Ses liens vers le lore passent à lore/.
    page = (ROOT / "prototype-ocr" / "index.html").read_text(encoding="utf-8")
    relais = relais_des_retours(page)
    page = page.replace("../Site_lore_Dofus_Sylvestre.html", "lore/")
    page = page.replace('<meta name="viewport"', META_PAGE, 1)
    (OUT / "index.html").write_text(with_sw(with_date(page), "./"), encoding="utf-8", newline="\n")
    for f in ("personnages.json", "pnj.tsv"):           # pnj.tsv : fiche de tous les PNJ (tts-server/fiche_pnj.py)
        shutil.copy2(ROOT / "prototype-ocr" / f, OUT / f)
    # Le lore, sous lore/ : ses liens vers la page des voix pointent vers l'accueil. Bandeau de contact seulement avec un
    # relais : il mène au formulaire de la page des voix (../#message), qui n'envoie rien sans relais.
    site = bandeau(assembler(), garder=bool(relais))
    site = site.replace('<meta name="viewport"', META_PAGE, 1)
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
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer">'
        '<meta http-equiv="refresh" content="0; url=../"><title>Voix des PNJ de Dofus</title></head>'
        '<body><a href="../">La page des voix a déménagé : clique ici.</a></body></html>\n', encoding="utf-8", newline="\n")
    (OUT / "404.html").write_text(PAGE_404, encoding="utf-8", newline="\n")   # GitHub Pages sert 404.html pour toute adresse inconnue
    (OUT / ".nojekyll").write_text("", encoding="utf-8")   # GitHub Pages : servir les fichiers tels quels
    sw = (ROOT / "sources" / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", time.strftime("%Y%m%d%H%M%S"))
    sw = sw.replace("__LIBS__", empreinte(ROOT / "prototype-ocr" / "lib"))
    (OUT / "sw.js").write_text(sw, encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "prototype-ocr" / "voix", OUT / "voix")  # voix entraînées par le projet
    shutil.copytree(ROOT / "prototype-ocr" / "lib", OUT / "lib")    # bibliothèques et polices hébergées (aucun CDN)
    (OUT / "_headers").write_text(HEADERS, encoding="utf-8", newline="\n")
    # Fichiers gardés à l'installation du service worker : s'il en manquait un, il ne s'installerait plus, et les
    # visiteurs garderaient l'ancien (et ses vieilles bibliothèques).
    for f in re.findall(r'"\./([^"]*)"', re.search(r"const PRECACHE = \[(.*?)\];", sw, re.S).group(1)):
        if not (OUT / (f + "index.html" if f == "" or f.endswith("/") else f)).is_file():
            raise SystemExit(f"sw.js : ./{f} est gardé à l'installation mais manque dans {OUT}")
    n = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"{n} fichiers dans {OUT}" + (" (lore avec bandeau de contact : relais branché)" if relais else " (lore sans bandeau de contact : pas de relais)"))


if __name__ == "__main__":
    main()
