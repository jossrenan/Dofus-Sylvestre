"""Version « artifact Claude » du site.

Un artifact bloque les images d'autres sites : on télécharge donc les images du jeu
utilisées par la page (icônes des Dofus, illustrations, carte en tuiles basse
résolution) depuis DofusDB et on les sert comme fichiers de l'artifact.
Sortie dans sources/_artifact/ (hors git : ces images appartiennent à Ankama).

Usage : python sources/build_site.py && python sources/build_artifact.py
Puis publier sources/_artifact/ (index.html + img/...) dans l'artifact.
"""
import os, re, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "Site_lore_Dofus_Sylvestre.html")
OUT = os.path.join(ROOT, "sources", "_artifact")
BASE = "https://api.dofusdb.fr/img/"
UA = {"User-Agent": "Mozilla/5.0 (site de lore local)"}

html = open(SRC, encoding="utf-8").read()
paths = []
dofus = re.search(r"const DOFUS=\{([^}]*)\}", html).group(1)
paths += [f"items/{i}.png" for i in re.findall(r":(\d+)", dofus)]
art = re.search(r"const ART=\{(.*?)\};", html, re.S).group(1)
paths += sorted({f"monsters/{g}.png" for g in re.findall(r"\[(\d+),\"", art)})
paths += [f"worlds/1/0.2/{i}.jpg" for i in range(1, 65)]


def get(rel):
    dest = os.path.join(OUT, "img", *rel.split("/"))
    if os.path.exists(dest):
        return rel, True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        data = urllib.request.urlopen(urllib.request.Request(BASE + rel, headers=UA), timeout=15).read()
    except Exception:
        return rel, False
    open(dest, "wb").write(data)
    time.sleep(0.05)
    return rel, True


with ThreadPoolExecutor(4) as pool:
    res = dict(pool.map(get, paths))
missing = [r for r, ok in res.items() if not ok]

# Les URL DofusDB deviennent des chemins relatifs vers les fichiers de l'artifact.
page = html.replace(BASE, "img/")
# Pas de tuiles détaillées dans l'artifact : on ne garde que la carte basse résolution.
page = page.replace("if(vb.w<W0*.5){", "if(false){")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(page)
print(f"{len(paths) - len(missing)} images, {len(missing)} manquantes {missing or ''}")
print("Sortie :", OUT)
