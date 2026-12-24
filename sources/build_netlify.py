"""Fabrique le dossier du site en ligne : site-netlify/ (exclu de git). Publié sur GitHub Pages par
.github/workflows/pages.yml. Netlify n'est plus utilisé : GitHub Pages ignore _headers et _redirects (syntaxe Netlify,
gardés sans effet). Ce que ces fichiers faisaient est donc refait dans les pages elles-mêmes : <meta name="robots">
(pas d'indexation), <meta name="referrer" content="no-referrer"> (aucune adresse envoyée aux sites tiers), une page de
redirection pour /prototype-ocr/ et 404.html (page d'erreur en français). Les en-têtes de sécurité (nosniff, DENY) ne
peuvent pas être posés sur GitHub Pages ; la politique de sécurité du contenu (CSP) est posée en <meta> dans les deux
pages en ligne (voir avec_csp plus bas), jamais dans les sources ni dans le lore autonome.

Contenu : la page « Voix des PNJ » en page d'accueil (index.html), ses fiches personnages.json et pnj.tsv et ses voix
maison (voix/), le site du lore sous lore/, _redirects (anciennes adresses /prototype-ocr/ vers l'accueil),
sw.js (le site s'ouvre sans connexion après une première visite) et _headers (pas d'indexation par les moteurs de recherche, en-têtes de sécurité).
Les images du jeu ne sont pas copiées : la page en ligne les lit chez DofusDB.
Le lore est assemblé ici comme Site_lore_Dofus_Sylvestre.html (build_site.py), à une différence près : son bandeau de
contact propose aussi « Écris-moi un message » (formulaire de la page des voix) quand le relais des retours est branché
(RELAIS non vide dans prototype-ocr/index.html). Sinon, il donne seulement le contact en jeu.
La publication lance sources/build_site.py, puis ce script.
"""

import re
import sys
import json
import shutil
import time
import base64
import hashlib
from pathlib import Path
from urllib.parse import urlsplit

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
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 rx=%277%27 fill=%27%2317331f%27/%3E%3Cellipse cx=%2716%27 cy=%2717%27 rx=%279%27 ry=%2711%27 fill=%27%23e8a845%27/%3E%3Cpath d=%27M16 9c-4 4-4 10 0 15 4-5 4-11 0-15z%27 fill=%27%2317331f%27/%3E%3C/svg%3E">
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


def origine(adresse):
    """« https://hote:port/chemin » -> « https://hote:port » (ce qu'une règle CSP attend)."""
    u = urlsplit(adresse)
    if u.scheme not in ("http", "https") or not u.netloc:
        raise SystemExit(f"adresse sans origine utilisable pour la CSP : {adresse!r}")
    return f"{u.scheme}://{u.netloc}"


def serveur_local(page):
    """Adresse du serveur local du propriétaire (const POCKET de la page des voix). La page en ligne ne l'appelle pas
    (HOSTED), mais la même page servie en local (localhost, 127.0.0.1) l'appelle : sa règle CSP doit le permettre."""
    m = re.search(r'^const POCKET = "([^"]+)";', page, re.M)
    if not m:
        raise SystemExit('prototype-ocr/index.html : « const POCKET = "…"; » introuvable')
    return origine(m.group(1))


# ---------- Politique de sécurité du contenu (CSP) des pages en ligne ----------
# Posée ici, à la construction, et seulement sur les pages du site en ligne (accueil = page des voix, lore/index.html) :
# jamais dans les sources ni dans le lore autonome (Site_lore_Dofus_Sylvestre.html), pour qu'une modification des
# sources ne casse jamais rien hors ligne. GitHub Pages ne permet pas d'en-têtes : elle est donc dans une balise
# <meta http-equiv="Content-Security-Policy">, placée juste après <meta charset>, avant tout script. Une balise <meta>
# ne peut pas porter frame-ancestors, report-uri ni sandbox (ignorés par les navigateurs) : ils ne sont pas mis.
# 404.html (une feuille de style, aucun script) et prototype-ocr/index.html (redirection <meta refresh>, aucun script)
# n'en ont pas besoin.
# Les scripts écrits dans les pages (<script> sans src) sont permis un par un, par leur empreinte SHA-256 calculée
# ici sur le texte final (après tous les remplacements, inscription du service worker comprise) : un script ajouté
# ou modifié dans les sources reçoit sa nouvelle empreinte à la construction suivante, sans rien régler à la main.
SCRIPT_EN_LIGNE = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.S | re.I)
TYPES_JS = {"", "text/javascript", "application/javascript", "module"}


def empreintes_scripts(html):
    """Empreintes CSP ('sha256-…') des scripts écrits dans la page et exécutés : ceux sans src, de type JavaScript
    (le texte de la carte des personnages, <script type="text/markdown">, n'est pas exécuté : pas d'empreinte)."""
    vues = []
    for m in SCRIPT_EN_LIGNE.finditer(html):
        attrs, corps = m.group(1), m.group(2)
        if re.search(r"\ssrc\s*=", attrs):
            continue
        t = re.search(r"""\stype\s*=\s*["']?([^"'\s>]*)""", attrs)
        if (t.group(1).lower() if t else "") not in TYPES_JS:
            continue
        corps = corps.replace("\r\n", "\n").replace("\r", "\n")   # le navigateur lit les fins de ligne ainsi
        e = "'sha256-" + base64.b64encode(hashlib.sha256(corps.encode("utf-8")).digest()).decode("ascii") + "'"
        if e not in vues:
            vues.append(e)
    return vues


def csp(html, connexions, page_des_voix):
    """Règle CSP d'une page en ligne, directive par directive :
    - default-src 'none' : tout ce qui n'est pas permis plus bas est refusé (cadres, manifeste, préchargements…).
    - script-src : les fichiers du site ('self' : lib/, voix/moteur.js, voix/prononciation.js), les scripts écrits
      dans la page par leur empreinte (jamais 'unsafe-inline' ni 'unsafe-eval'), et 'wasm-unsafe-eval' pour compiler
      WebAssembly (découpage en sons piper-phonemize sur la page ; onnxruntime-web et tesseract.js dans leurs workers,
      dont celui de tesseract, créé depuis une adresse blob:, suit cette même règle).
    - style-src : fonts.css ('self') et les styles écrits dans la page, ses attributs style="…", la feuille que
      markmap ajoute à la carte des personnages et celle de la fenêtre flottante (Picture-in-Picture, qui hérite de
      cette règle) : 'unsafe-inline', sans risque pour les scripts.
    - img-src : le site, data: (icône de l'onglet, petits dessins des feuilles de style), les images du jeu chez
      DofusDB (icônes des Dofus, tuiles de la carte, monstres du lore) ; blob: sur la page des voix (image collée ou
      ouverte dans l'atelier, capture d'une bulle jointe à un signalement).
    - font-src 'self' : Cinzel et Inter, hébergées dans lib/fonts/.
    - connect-src : fetch et EventSource. Le site lui-même (fiches, pnj.tsv, modèles de voix .onnx, données des
      bibliothèques), plus les adresses propres à chaque page (DofusDB, compteur public des téléchargements, serveur
      local du propriétaire, relais des retours quand il est branché). data: sur la page des voix : le moteur de
      tesseract.js porte son WebAssembly en data: et le lit d'abord par fetch (refusé, il se rabattait sur un décodage
      plus lent, avec une erreur CSP dans la console) ; une adresse data: ne sort pas de la page.
    - media-src blob: : les phrases lues sont des sons créés dans la page (URL.createObjectURL).
    - worker-src : 'self' pour le service worker (sw.js) et les workers d'onnxruntime-web (lib/ort/), blob: pour
      le minuteur de la surveillance et le worker de tesseract.js (page des voix seulement).
    - base-uri 'self' : une balise <base> injectée ne peut pas détourner les adresses relatives de la page.
    - object-src 'none' : aucun plugin (<object>, <embed>).
    - form-action 'self' : un formulaire ne peut rien envoyer ailleurs (les formulaires de la page sont envoyés par
      script, vers le relais, permis par connect-src)."""
    scripts = " ".join(["'self'", "'wasm-unsafe-eval'"] + empreintes_scripts(html))
    regles = [
        ("default-src", "'none'"),
        ("script-src", scripts),
        ("style-src", "'self' 'unsafe-inline'"),
        ("img-src", "'self' data: " + ("blob: " if page_des_voix else "") + "https://api.dofusdb.fr"),
        ("font-src", "'self'"),
        ("connect-src", " ".join(["'self'"] + (["data:"] if page_des_voix else []) + connexions)),
        ("media-src", "blob:"),
        ("worker-src", "'self'" + (" blob:" if page_des_voix else "")),
        ("base-uri", "'self'"),
        ("object-src", "'none'"),
        ("form-action", "'self'"),
    ]
    return "; ".join(f"{k} {v}" for k, v in regles)


def avec_csp(html, connexions, page_des_voix=False):
    """Pose la règle CSP juste après <meta charset> : une règle <meta> ne vaut que pour ce qui la suit."""
    CHARSET = '<meta charset="utf-8">'
    i, premier_script = html.find(CHARSET), html.find("<script")
    if i < 0 or 0 <= premier_script < i:
        raise SystemExit('CSP : <meta charset="utf-8"> introuvable avant le premier script')
    regle = csp(html, connexions, page_des_voix).replace('"', "&quot;")
    i += len(CHARSET)
    return html[:i] + f'\n<meta http-equiv="Content-Security-Policy" content="{regle}">' + html[i:]


# Adresses appelées par fetch : DofusDB (fiche et texte exact des PNJ, page des voix) et le compteur public des
# téléchargements des voix (Abacus : total en pied de page, +1 à chaque modèle téléchargé, sur les deux pages).
DOFUSDB = "https://api.dofusdb.fr"
COMPTEUR = "https://abacus.jasoncameron.dev"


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
    # CSP : DofusDB, compteur, serveur local (page servie en local) et relais quand il est branché. Chaque adresse doit
    # être celle que la page appelle vraiment : une adresse changée dans la page sans l'être ici arrêterait la construction.
    for adresse in (DOFUSDB + "/", COMPTEUR + "/"):
        if adresse not in page:
            raise SystemExit(f"CSP : {adresse} n'est plus appelée par la page des voix, revoir connect-src")
    connexions = [DOFUSDB, COMPTEUR, serveur_local(page)] + ([origine(relais)] if relais else [])
    page = avec_csp(with_sw(with_date(page), "./"), connexions, page_des_voix=True)
    (OUT / "index.html").write_text(page, encoding="utf-8", newline="\n")
    for f in ("personnages.json", "pnj.tsv"):           # pnj.tsv : fiche de tous les PNJ (tts-server/fiche_pnj.py)
        shutil.copy2(ROOT / "prototype-ocr" / f, OUT / f)
    # Le lore, sous lore/ : ses liens vers la page des voix pointent vers l'accueil. Bandeau de contact toujours là (contact
    # en jeu) ; avec un relais, il mène aussi au formulaire de la page des voix (../#message), qui n'envoie rien sans relais.
    site = bandeau(assembler(), garder=bool(relais))
    site = site.replace('<meta name="viewport"', META_PAGE, 1)
    site = site.replace('href="prototype-ocr/"', 'href="../"')
    # CSP du lore : le moteur des voix (voix/moteur.js, lecture des chapitres) appelle le compteur des téléchargements.
    if COMPTEUR + "/" not in (ROOT / "prototype-ocr" / "voix" / "moteur.js").read_text(encoding="utf-8"):
        raise SystemExit(f"CSP : {COMPTEUR}/ n'est plus appelée par voix/moteur.js, revoir connect-src du lore")
    site = avec_csp(with_sw(with_date(site), "../"), [COMPTEUR])
    (OUT / "lore" / "index.html").write_text(site, encoding="utf-8", newline="\n")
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
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 rx=%277%27 fill=%27%2317331f%27/%3E%3Cellipse cx=%2716%27 cy=%2717%27 rx=%279%27 ry=%2711%27 fill=%27%23e8a845%27/%3E%3Cpath d=%27M16 9c-4 4-4 10 0 15 4-5 4-11 0-15z%27 fill=%27%2317331f%27/%3E%3C/svg%3E">'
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
    print(f"{n} fichiers dans {OUT}" + (" (bandeau du lore avec le lien du message : relais branché)" if relais else " (bandeau du lore : contact en jeu seulement, pas de relais)"))


if __name__ == "__main__":
    main()
