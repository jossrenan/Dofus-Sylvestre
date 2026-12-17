"""Fiche de qualité des voix : toutes les mesures réunies dans docs/fiche_qualite_des_voix.md.

Sources (toutes dans le dépôt) :
  voix_catalogue.json      fiche de chaque voix : moteur, langue, licence, hauteur, sexe, registre
  voix_auto.json           mesures automatiques : qualité (UTMOS), clarté (Whisper), âge et sexe estimés
  voix_corrections.json    tes corrections après écoute (facultatif, hors dépôt)
  clarte_navigateur.json   clarté des voix du mode « sans installation » et de leurs variantes

La règle « voix retenue » est la même que celle de la page (usableVoice dans prototype-ocr/index.html).

Lancer depuis le dossier du projet, après une nouvelle mesure :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\fiche_voix.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from server import merge_auto  # noqa: E402  (même fusion des mesures que le serveur)

OUT = HERE.parent / "docs" / "fiche_qualite_des_voix.md"
CLARTE_MIN = 0.80      # identique à la page
QUALITE_MIN = 2.0      # note UTMOS minimale (1 à 5)


def load(name):
    p = HERE / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def fiches():
    cat, auto, fixes = load("voix_catalogue.json"), load("voix_auto.json"), load("voix_corrections.json")
    out = {}
    for n, f in cat.items():
        f = dict(f)
        if isinstance(auto.get(n), dict):
            merge_auto(f, auto[n])
        if isinstance(fixes.get(n), dict):
            f.update(fixes[n])
        out[n] = f
    return out


def verdict(f):
    """Raisons du refus (liste vide = voix retenue), dans l'ordre de la page."""
    why = []
    if f.get("exclue"):
        why.append("exclue à l'écoute")
    if f.get("qualite"):
        if f["qualite"] <= 2:
            why.append(f"ta note {f['qualite']}/5")
    else:
        if f.get("qualite_auto") is not None and f["qualite_auto"] < QUALITE_MIN:
            why.append(f"qualité {f['qualite_auto']:.2f} < {QUALITE_MIN}")
        if f.get("clarte") is not None and f["clarte"] < CLARTE_MIN:
            why.append(f"clarté {f['clarte']:.3f} < {CLARTE_MIN}")
    if not f.get("sexe"):
        why.append("sexe inconnu")
    elif not f.get("sexe_sur"):
        why.append("sexe incertain")
    return why


def num(x, fmt):
    return format(x, fmt) if isinstance(x, (int, float)) else "–"


def row(n, f, why=None):
    cells = [f"`{n}`", f.get("moteur", "–"), f.get("langue", "–"),
             (f.get("sexe") or "?") + ("" if f.get("sexe_sur") else " (?)"),
             f.get("registre") or "–", f.get("age") or "–",
             num(f.get("hauteur"), "d") + (" Hz" if f.get("hauteur") else ""),
             num(f.get("qualite_auto"), ".2f"), num(f.get("clarte"), ".3f"), f.get("licence") or "–"]
    if why is not None:
        cells.append(", ".join(why) or "retenue")
    return "| " + " | ".join(cells) + " |"


HEAD = ("| Voix | Moteur | Langue | Sexe | Registre | Âge | Hauteur | Qualité | Clarté | Licence |",
        "|---|---|---|---|---|---|---|---|---|---|")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    F = fiches()
    keep = {n: f for n, f in F.items() if not verdict(f)}
    drop = {n: f for n, f in F.items() if verdict(f)}
    by_cl = lambda d: sorted(d.items(), key=lambda kv: (-(kv[1].get("clarte") or 0), kv[0]))
    fr = [n for n, f in keep.items() if f.get("langue") == "français"]
    sexes = lambda d: (sum(f.get("sexe") == "F" for f in d.values()), sum(f.get("sexe") == "M" for f in d.values()))
    kf, km = sexes(keep)

    L = ["# Fiche de qualité des voix",
         "",
         "Toutes les mesures faites sur les voix du projet, et la règle qui décide lesquelles sont données aux PNJ.",
         "Fichier généré par `tts-server/fiche_voix.py` à partir des données du dépôt : ne pas le modifier à la main,",
         "relancer le script après une nouvelle mesure.",
         "",
         "## En bref",
         "",
         f"- **{len(F)} voix mesurées** : Pocket TTS (voix du catalogue Kyutai) et Piper (modèles français de rhasspy/piper-voices).",
         f"- **{len(keep)} voix retenues** ({kf} femmes, {km} hommes) : {len(fr)} françaises et {len(keep) - len(fr)} à léger accent étranger.",
         f"- **{len(drop)} voix écartées**, avec la raison pour chacune (tableau en bas).",
         "",
         "## Comment les voix ont été mesurées",
         "",
         "| Mesure | Outil | Ce qu'elle dit | Script |",
         "|---|---|---|---|",
         "| **Clarté** (0 à 1) | Whisper small (OpenAI, MIT) retranscrit 4 répliques typiques de PNJ dites par la voix ; on compte les mots perdus ou déformés | Si la voix avale ou change des mots. 1 = tout compris | `clarte_auto.py` |",
         "| **Qualité** (1 à 5) | UTMOS, note de naturel prédite par un modèle | Si le son est naturel ou robotique. Ne voit pas les mots déformés | `notes_auto.py` |",
         "| **Âge, sexe estimés** | modèle wav2vec2 âge/sexe, voté avec le corpus et la hauteur | Âge apparent ; sexe « sûr » seulement si les indices concordent | `notes_auto.py` |",
         "| **Hauteur** (Hz) | hauteur médiane de la voix | Registre grave, moyen ou aigu ; sexe quand le corpus ne le donne pas | `catalogue.py` |",
         "",
         "Répliques de test (`clarte_auto.py`) : la phrase longue de l'Astrubien parano (« Tu savais que le zaap d'Astrub… »),",
         "« La milice ne fait rien… », « Grâce à mes binocles spéciales… » et « Ramène-moi trois plumes de Tofu… ».",
         "Les noms propres du jeu (zaap, Crocodailles, Tofu) coûtent un peu à toutes les voix : la clarté se compare entre voix.",
         "",
         "## Règle « voix retenue »",
         "",
         "Identique à la page (`usableVoice` dans `prototype-ocr/index.html`). Une voix est donnée aux PNJ si :",
         "",
         "1. elle n'est pas exclue à l'écoute ;",
         "2. sa qualité est d'au moins 2 (ou ta note d'écoute, si tu en as donné une, est au-dessus de 2) ;",
         "3. sa **clarté est d'au moins 0,80** : à 0,72, sept voix limites passaient (cinq lecteurs MLS, Fantine, George)",
         "   et faisaient buter le texte, par exemple sur l'Astrubien parano ;",
         "4. son sexe est connu et sûr.",
         "",
         "Les voix à accent étranger sont proposées si la case « accents » est cochée (réglage par défaut).",
         "",
         "Les niveaux Piper « low », « medium » et « high » ne sont **pas** des notes de qualité : ils disent la taille du modèle",
         "et la finesse du son (16 kHz pour low, 22 kHz pour medium et high). Seules la clarté et la qualité mesurées comptent.",
         "",
         f"## Les {len(keep)} voix retenues",
         "",
         *HEAD,
         *(row(n, f) for n, f in by_cl(keep)),
         ""]

    web = load("clarte_navigateur.json")
    if web:
        L += ["## Mode « sans installation » (voix dans le navigateur)",
              "",
              "Mesuré par `clarte_navigateur.py`, même méthode que la clarté ci-dessus. Les variantes de hauteur sont",
              "produites plus lentement puis lues plus vite : même débit, hauteur × 0,88 (grave) ou × 1,12 (aiguë).",
              "La page utilise × 0,9 et × 1,1, un peu moins forts que ce qui a été mesuré. Retenues : Siwis, Jessica, Pierre, Gilles et Tom avec leurs deux variantes (15 voix). MLS 1840 est écarté (0,781 à hauteur normale). Tom : modèle Piper MIT, enregistrements sous licence AGPLv3. sylvestre_estelle : voix entraînée par le projet (entrainement-voix/), moyenne de 3 mesures ; normale et grave retenues, aiguë écartée.",
              "",
              "| Voix | Grave (× 0,88) | Normale | Aiguë (× 1,12) |",
              "|---|---|---|---|"]
        names = sorted({k.split("@")[0] for k in web})
        for v in names:
            c = [web.get(f"{v}@{r}") for r in ("0.88", "1.0", "1.12")]
            L.append(f"| {v} | " + " | ".join(
                ("**" + format(x, ".3f") + "**" if x >= CLARTE_MIN else format(x, ".3f")) if x is not None else "–" for x in c) + " |")
        L += ["", "En gras : au moins 0,80, le seuil de la page.", ""]

    L += [f"## Les {len(drop)} voix écartées",
          "",
          HEAD[0][:-1] + "| Raison |",
          HEAD[1] + "---|",
          *(row(n, f, verdict(f)) for n, f in by_cl(drop)),
          ""]
    OUT.write_text("\n".join(L), encoding="utf-8", newline="\n")
    print(f"{OUT} : {len(keep)} retenues, {len(drop)} écartées.")


if __name__ == "__main__":
    main()
