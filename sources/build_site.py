"""Assemble le site en un seul fichier hors ligne : Site_lore_Dofus_Sylvestre.html.

Source : sources/site/index.html (page) + sources/site/content.json (texte, généré par make_site.py).
Le contenu est inclus dans la page, et les liens vers la page des voix sont recalés pour la racine.
Le bandeau de contact donne le contact en jeu (/w Jojotora). Le lien vers « Écrire un message » de la page des voix n'est
jamais dans ce fichier, donc jamais sur le site local non plus (serveur_site.py sert ce fichier) : il n'y a pas de relais
des retours hors ligne. Le site en ligne l'ajoute quand le relais est branché : sources/build_netlify.py appelle
assembler() et bandeau() ci-dessous.
Lancer depuis le dossier du projet :  python sources/build_site.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Le bandeau de contact et sa feuille de style (marge du bas de la page, --bandeau : place gardée pour lui en bas de l'écran),
# chacun entre <!-- bandeau-contact … --> et <!-- /bandeau-contact --> dans sources/site/index.html ; dans le bandeau,
# <!-- avec-relais --> (lien du message) et <!-- sans-relais --> (contact en jeu seul).
MARQUE = re.compile(r"<!-- /?bandeau-contact[^>]*-->\n?")


def assembler():
    """La page du lore, contenu inclus, avec le bandeau de contact et ses marques."""
    page = (ROOT / "sources/site/index.html").read_text(encoding="utf-8")
    content = json.loads((ROOT / "sources/site/content.json").read_text(encoding="utf-8"))
    # Parcours détaillé quête par quête (facultatif, sous certains chapitres)
    parcours = json.loads((ROOT / "sources/site/parcours.json").read_text(encoding="utf-8"))
    content["parcours"] = {k: v for k, v in parcours.items() if not k.startswith("_") and k != "ordre"}
    content["ordre_quetes"] = parcours.get("ordre", [])
    # Carnet de route : le lore à l'étape où en est le joueur
    content["carnet"] = json.loads((ROOT / "sources/site/carnet.json").read_text(encoding="utf-8"))["etapes"]
    # Sources dans le jeu : quêtes (fiches DofusDB) et livres de chaque chapitre, noms des quêtes citées par le carnet
    src = json.loads((ROOT / "sources/site/sources.json").read_text(encoding="utf-8"))
    content["sources"] = {"chapitres": src["chapitres"], "noms": src["noms"]}

    FETCH = 'fetch("content.json").then(r=>r.json()).then(d=>{'
    assert page.count(FETCH) == 1, "chargement du contenu introuvable dans la page"
    page = page.replace(FETCH, "Promise.resolve(window.__CONTENT__).then(d=>{")
    page = page.replace('href="../../prototype-ocr/"', 'href="prototype-ocr/"')
    data = json.dumps(content, ensure_ascii=False).replace("</", "<\\/")      # pas de « </script> » dans les données
    page = page.replace("<script>\n{\n", f"<script>window.__CONTENT__={data};</script>\n<script>\n{{\n", 1)
    assert "window.__CONTENT__=" in page, "point d'insertion du contenu introuvable"
    return page


def bandeau(page, garder):
    """Bandeau de contact du lore : toujours gardé (contact en jeu, /w Jojotora, voulu pour le début). Avec un relais
    (garder vrai), il propose aussi « Écris-moi un message » (formulaire de la page des voix) ; sans relais, le lien part."""
    page, n = MARQUE.subn("", page)
    assert n == 4, "bandeau de contact : marques introuvables dans sources/site/index.html"
    garde, jete = ("avec-relais", "sans-relais") if garder else ("sans-relais", "avec-relais")
    page, n1 = re.subn(rf"<!-- {jete} -->.*?<!-- /{jete} -->", "", page, flags=re.S)
    page, n2 = re.subn(rf"<!-- /?{garde} -->", "", page)
    assert n1 == 1 and n2 == 2 and "relais -->" not in page, "bandeau de contact : variantes introuvables"
    return page


def pour_la_racine(page):
    """Fichier autonome, à la racine du projet : la feuille des polices est dans prototype-ocr/lib/ (« ../lib/ » ne vaut
    que pour lore/index.html du site en ligne, où build_netlify.py garde le chemin d'origine)."""
    LIEN = '<link rel="stylesheet" href="../lib/fonts/fonts.css">'
    assert page.count(LIEN) == 1, "lien vers les polices introuvable dans sources/site/index.html"
    page = page.replace(LIEN, '<link rel="stylesheet" href="prototype-ocr/lib/fonts/fonts.css">')
    # Carte des personnages (d3, markmap) et moteur des voix : même déplacement que les polices.
    page = page.replace('"../lib/', '"prototype-ocr/lib/').replace('"../voix/', '"prototype-ocr/voix/')
    assert '"../' not in page, "chemin « ../ » restant dans le lore autonome"
    # Ouvert directement (file://), le navigateur refuse de lire les voix : les boutons « Écouter » sont cachés plutôt
    # que de finir sur « connexion coupée ». Servi par le site local (http://localhost:8000/), ils restent.
    CACHE = ('<style>.hors-ligne .ecoute,.hors-ligne .h2play,.hors-ligne .suiteplay,.hors-ligne [aria-label^="Écouter"]'
             '{display:none!important}</style>'
             '<script>if(location.protocol==="file:")document.documentElement.classList.add("hors-ligne")</script>')
    assert page.count("</head>") == 1
    return page.replace("</head>", CACHE + "</head>")


if __name__ == "__main__":
    page = pour_la_racine(bandeau(assembler(), garder=False))
    (ROOT / "Site_lore_Dofus_Sylvestre.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"Site_lore_Dofus_Sylvestre.html : {len(page) // 1024} Ko")
