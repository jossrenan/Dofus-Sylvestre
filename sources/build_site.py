"""Assemble le site en un seul fichier hors ligne : Site_lore_Dofus_Sylvestre.html.

Source : sources/site/index.html (page) + sources/site/content.json (texte, généré par make_site.py).
Le contenu est inclus dans la page, et les liens vers la page des voix sont recalés pour la racine.
Lancer depuis le dossier du projet :  python sources/build_site.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
page = (ROOT / "sources/site/index.html").read_text(encoding="utf-8")
content = json.loads((ROOT / "sources/site/content.json").read_text(encoding="utf-8"))
# Parcours détaillé quête par quête (facultatif, sous certains chapitres)
parcours = json.loads((ROOT / "sources/site/parcours.json").read_text(encoding="utf-8"))
content["parcours"] = {k: v for k, v in parcours.items() if not k.startswith("_") and k != "ordre"}
content["ordre_quetes"] = parcours.get("ordre", [])
# Carnet de route : le lore à l'étape où en est le joueur
content["carnet"] = json.loads((ROOT / "sources/site/carnet.json").read_text(encoding="utf-8"))["etapes"]

FETCH = 'fetch("content.json").then(r=>r.json()).then(d=>{'
assert page.count(FETCH) == 1, "chargement du contenu introuvable dans la page"
page = page.replace(FETCH, "Promise.resolve(window.__CONTENT__).then(d=>{")
page = page.replace('href="../../prototype-ocr/"', 'href="prototype-ocr/"')
data = json.dumps(content, ensure_ascii=False).replace("</", "<\\/")      # pas de « </script> » dans les données
page = page.replace("<script>\n{\n", f"<script>window.__CONTENT__={data};</script>\n<script>\n{{\n", 1)
assert "window.__CONTENT__=" in page, "point d'insertion du contenu introuvable"

(ROOT / "Site_lore_Dofus_Sylvestre.html").write_text(page, encoding="utf-8", newline="\n")
print(f"Site_lore_Dofus_Sylvestre.html : {len(page) // 1024} Ko")
