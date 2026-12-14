"""Test du serveur sans le laisser tourner : il démarre dans un thread, on l'interroge, puis il s'arrête.

Lancer depuis le dossier du projet :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\test_server.py
"""

import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import server  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

engine = server.Engine("french", quantize=True)
hk = server.Hotkeys()
httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(engine, hk))
httpd.daemon_threads = True
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port}"


def call(path, body=None, origin="http://localhost:8000", method=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method)
    if origin:
        req.add_header("Origin", origin)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


failures = 0


def check(name, cond):
    global failures
    failures += not cond
    print(("OK     " if cond else "ÉCHEC  ") + name)


s, h, b = call("/voices")
check("GET /voices répond 200 et liste estelle", s == 200 and "estelle" in json.loads(b)["voices"])
check("en-tête CORS pour la page", h.get("Access-Control-Allow-Origin") == "http://localhost:8000")

s, h, b = call("/tts", {"text": "Rêve le monde, mortel.", "voice": "estelle"})
check("POST /tts renvoie un WAV", s == 200 and h.get("Content-Type") == "audio/wav" and b[:4] == b"RIFF" and len(b) > 10000)

# Phrase longue sans ponctuation (Astrubien parano) : découpée avant Pocket TTS, aucun mot sauté.
import logging  # noqa: E402
LONG = ("… Tu savais que le zaap d'Astrub était connecté à une cité lointaine habitée par des "
        "Crocodailles invisibles qui aiment la chair fraîche ? La milice ne fait rien, alors c'est moi qui monte la garde !")
pieces = server.split_long(LONG)
check("phrase longue découpée en morceaux courts", len(pieces) >= 3 and all(len(t) <= server.MAX_PIECE for t, _ in pieces))
check("découpe devant « qui », pas au milieu d'un groupe", pieces[1][0].startswith("qui aiment"))
warned = []
class _Catch(logging.Handler):
    def emit(self, record):
        if "skip words" in record.getMessage():
            warned.append(record.getMessage())
logging.getLogger("pocket_tts").addHandler(_Catch())
s, h, b = call("/tts", {"text": LONG, "voice": "alba"})
check("phrase longue lue sans avertissement « mots sautés »", s == 200 and b[:4] == b"RIFF" and not warned)

s, h, b = call("/tts", {"text": "Bonjour.", "voice": "estelle"}, origin="https://exemple.com")
check("autre site refusé (403)", s == 403)

s, h, b = call("/tts", {"text": "Rêve le monde.", "voice": "marius"})
check("voix du catalogue (marius) en français", s == 200 and b[:4] == b"RIFF")

if engine.piper.voices:
    s, h, b = call("/tts", {"text": "Rêve le monde.", "voice": "piper-pierre"})
    check("voix Piper (piper-pierre)", s == 200 and b[:4] == b"RIFF")
    s, h, b = call("/voices")
    info = json.loads(b).get("info", {})
    check("fiches des voix (sexe) renvoyées", info.get("piper-pierre", {}).get("sexe") in ("F", "M"))

if not engine.cloning:
    s, h, b = call("/tts", {"text": "Bonjour.", "voice": "fr-01"})
    check("voix clonée refusée sans accès au clonage (400)", s == 400)

s, h, b = call("/tts", {"text": "Bonjour.", "voice": "../../secret"})
check("chemin de voix refusé (400)", s == 400)

s, h, b = call("/tts", {"text": "x" * 700})
check("texte trop long refusé (400)", s == 400)

s, h, b = call("/tts", None, method="OPTIONS")
check("pré-vol CORS (204)", s == 204 and h.get("Access-Control-Allow-Methods"))

# Raccourcis globaux : enregistrement d'une combinaison improbable, puis flux d'événements.
s, h, b = call("/hotkeys", {"skip": "ctrl+alt+shift+F24", "clear": "ctrl+alt+shift+Pouet"})
d = json.loads(b)
if hk.supported:
    check("raccourci global enregistré", s == 200 and d["actifs"].get("skip") == "ctrl+alt+shift+F24")
    check("touche inconnue signalée", "clear" in d["erreurs"])
got = []
def listen():
    req = urllib.request.Request(base + "/events", headers={"Origin": "http://localhost:8000"})
    with urllib.request.urlopen(req, timeout=10) as r:
        for line in r:
            if line.startswith(b"data: "):
                got.append(line[6:].strip().decode()); return
t = threading.Thread(target=listen, daemon=True); t.start()
import time; time.sleep(0.5)
hk.emit("skip")   # comme un appui sur la touche
t.join(5)
check("appui transmis à la page par /events", got == ["skip"])
s, h, b = call("/events", origin="https://exemple.com")
check("flux d'événements refusé à un autre site (403)", s == 403)
call("/hotkeys", {})  # libère les raccourcis

# Fiche PNJ et texte exact (données du jeu, réseau requis : ignoré hors ligne)
s, h, b = call("/pnj", {"nom": "Mériana", "texte": "Rêve le monde, mortel. Ignare ce pâle reflet que l'on nomrne réalité : rêve le monde tel qu'il est vraiment."})
d = json.loads(b)
if "erreur" in d:
    print("—      fiche PNJ non testée (hors ligne) : " + d["erreur"])
else:
    check("fiche PNJ : Mériana femme d'après le jeu", (d["pnj"] or {}).get("sexe") == "F")
    s, h, b = call("/pnj", {"nom": "", "texte": "Rêve le monde, mortel. Ignare ce pâle reflet que l'on nomrne réalité : rêve le monde tel qu'il est vraiment."})
    m = json.loads(b)["message"] or {}
    check("texte exact retrouvé malgré les fautes d'OCR", m.get("texte", "").startswith("Rêve le monde, mortel. Ignore"))
# Notes automatiques : vote du sexe et note du modèle dans la fiche
f = {"sexe": "F", "sexe_source": "hauteur mesurée", "hauteur": 150}
server.merge_auto(f, {"qualite_auto": 3.1, "age_auto": 62, "age_estime": "âgé", "sexe_auto": "M", "sexe_auto_p": 0.97})
check("vote du sexe (modèle sûr + hauteur) et âge estimé", f["sexe"] == "M" and f["sexe_sur"] and f["age"] == "âgé" and f["qualite_auto"] == 3.1)
f = {"sexe": "F", "sexe_source": "jeu de données", "hauteur": 150}
server.merge_auto(f, {"sexe_auto": "M", "sexe_auto_p": 0.75})
check("indices en désaccord sans modèle très sûr : sexe à confirmer", f["sexe"] == "M" and not f["sexe_sur"])

# Notes d'écoute : écrites dans un fichier temporaire, jamais dans tes vraies notes.
import tempfile
server.CORRECTIONS = Path(tempfile.mkdtemp()) / "voix_corrections.json"
s, h, b = call("/voix-notes", {"voix": "marius", "notes": {"sexe": "M", "qualite": 4, "age": "adulte"}})
d = json.loads(b)
check("note d'écoute enregistrée", s == 200 and d["notes"] == {"sexe": "M", "qualite": 4, "age": "adulte"})
check("la fiche reprend la note (sexe corrigé, sûr)", d["fiche"].get("sexe_source") == "corrigé à l'écoute" and d["fiche"].get("qualite") == 4)
f0 = d["fiche"].get("hauteur") or 0
check("registre recalculé avec le sexe corrigé", not f0 or d["fiche"]["registre"] == ("grave" if f0 < 105 else "aigu" if f0 > 135 else "moyen"))
s, h, b = call("/voix-notes", {"voix": "marius", "notes": {"qualite": None}})
check("note effacée", "qualite" not in json.loads(b)["notes"])
s, h, b = call("/voix-notes", {"voix": "marius", "notes": {"qualite": 9}})
check("note invalide refusée (400)", s == 400)
s, h, b = call("/voix-notes", {"voix": "../x", "notes": {"qualite": 3}})
check("voix inconnue refusée (400)", s == 400)

s, h, b = call("/pnj", {"nom": "x"}, origin="https://exemple.com")
check("fiche PNJ refusée à un autre site (403)", s == 403)

# Cache DofusDB : deux requêtes longues qui ne diffèrent qu'à la fin ont des fichiers distincts
import dofusdb  # noqa: E402
u1 = dofusdb.API + "/npc-messages?" + "x" * 300 + "a"
u2 = dofusdb.API + "/npc-messages?" + "x" * 300 + "b"
check("cache DofusDB : pas de collision entre requêtes longues", dofusdb.cache_file(u1) != dofusdb.cache_file(u2))

# Code « #1 » du jeu remplacé par le nom du joueur lu dans la bulle, ou retiré
dofusdb._last_name["nom"] = ""
check("#1 -> nom lu dans la bulle", dofusdb.fill_placeholders("Bonjour, #1. Ta venue en ces lieux",
      "Bonjour, Sbyre-Xll. Ta venue en ces lieux") == "Bonjour, Sbyre-Xll. Ta venue en ces lieux")
dofusdb._last_name["nom"] = ""
check("#1 retiré si le nom n'est pas lu", dofusdb.fill_placeholders("Tu as été suivi, #1. Que les Douze",
      "Tu as ete suivi Que les Douze") == "Tu as été suivi. Que les Douze")

# PNJ reconnu d'après son message, même sans nom lu (index local des PNJ)
try:
    dofusdb.build_index()
    r = dofusdb.identify("", "Rêve le monde, mortel. Ignore ce pâle reflet que l'on nomme réalité")
    check("PNJ retrouvé par son message sans nom lu (Draconiros)", (r["pnj"] or {}).get("nom") == "Draconiros")
    r = dofusdb.identify("Draconiros", "Bonjour.")
    check("réplique banale : le nom bien lu est gardé", (r["pnj"] or {}).get("nom") == "Draconiros")
    r = dofusdb.identify("ire Hyl", "")
    check("nom abîmé retrouvé dans l'index (Sire Hyl)", (r["pnj"] or {}).get("nom") == "Sire Hyl")
except OSError:
    print("(index des PNJ : hors ligne, test sauté)")

# DNS rebinding : un Host qui n'est pas local est refusé
req = urllib.request.Request(base + "/voices", headers={"Host": "attaquant.example:8765"})
try:
    urllib.request.urlopen(req, timeout=10); code = 200
except urllib.error.HTTPError as e:
    code = e.code
check("hôte non local refusé (403)", code == 403)

s, h, b = call("/voix-notes", ["pas", "un", "objet"])
check("notes : corps JSON qui n'est pas un objet (400)", s == 400)
s, h, b = call("/tts", ["pas", "un", "objet"])
check("tts : corps JSON qui n'est pas un objet (400)", s == 400)

# Serveur du site : seules les pages du site, et seulement pour un hôte local
sys.path.insert(0, str(Path(__file__).parent.parent))
import serveur_site  # noqa: E402
site = ThreadingHTTPServer(("127.0.0.1", 0), serveur_site.Handler)
threading.Thread(target=site.serve_forever, daemon=True).start()
sbase = f"http://127.0.0.1:{site.server_address[1]}"
serveur_site.HOSTS.add(f"127.0.0.1:{site.server_address[1]}")


def site_get(path, host=None):
    r = urllib.request.Request(sbase + path, headers={"Host": host} if host else {})
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


check("site : page du lore servie", site_get("/Site_lore_Dofus_Sylvestre.html")[0] == 200)
check("site : page des voix servie", b"Voix des PNJ" in site_get("/prototype-ocr/")[1])
check("site : .git non servi (404)", site_get("/.git/config")[0] == 404)
check("site : notes et cache non servis (404)", site_get("/tts-server/voix_auto.json")[0] == 404)
check("site : remontée de dossier refusée (404)", site_get("/prototype-ocr/../README.md")[0] == 404)
check("site : hôte non local refusé (403)", site_get("/Site_lore_Dofus_Sylvestre.html", "attaquant.example:8000")[0] == 403)
site.shutdown()

httpd.shutdown()
print("Tous les tests passent." if not failures else f"{failures} échec(s).")
sys.exit(1 if failures else 0)
