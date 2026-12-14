"""Serveur local de synthèse vocale pour le prototype de lecture des dialogues.

Moteurs : Pocket TTS de Kyutai (https://github.com/kyutai-labs/pocket-tts ; code MIT,
modèle CC BY 4.0) et, si installé, Piper (voix françaises, voir piper_voices.py).
Les fiches des voix (sexe, hauteur, licence) viennent de voix_catalogue.json (catalogue.py).

Lancement (depuis le dossier du projet) :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\server.py

Le serveur n'écoute que sur 127.0.0.1 et ne répond qu'à la page du prototype
(http://localhost:8000). Il ne lit que la voix prédéfinie française ou les fichiers
de voix rangés dans tts-server/voices/.
"""

import argparse
import io
import json
import queue
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import scipy.io.wavfile
from pocket_tts import TTSModel

import dofusdb
from hotkeys import Hotkeys
from piper_voices import PiperBank

ALLOWED_ORIGINS = {"http://localhost:8000", "http://127.0.0.1:8000"}
# Voix du catalogue intégré : utilisables sans compte. « estelle » est la voix française ;
# les autres (anglaises, italiennes…) parlent aussi français avec le modèle français (testé).
try:
    from pocket_tts.utils.utils import _ORIGINS_OF_PREDEFINED_VOICES as _CATALOG
    PRESET_VOICES = ["estelle"] + sorted(n for n in _CATALOG if n != "estelle")
except ImportError:
    PRESET_VOICES = ["estelle"]
VOICES_DIR = Path(__file__).parent / "voices"

# Voix françaises libres du dépôt de Kyutai (jeu de données CML-TTS, licence CC BY 4.0),
# nommées fr-01 à fr-35. Ce sont des enregistrements : les utiliser demande le modèle « avec
# clonage de voix », réservé aux comptes Hugging Face qui ont accepté ses conditions.
# Le serveur vérifie au démarrage s'il y a accès, et ne les propose que dans ce cas.
_cml = json.loads((Path(__file__).parent / "voix_cml_fr.json").read_text(encoding="utf-8"))
CML_VOICES = {f"fr-{i + 1:02d}": f"hf://kyutai/tts-voices/cml-tts/fr/{vid}_enhanced.wav"
              for i, vid in enumerate(_cml["ids"])}
CATALOGUE = Path(__file__).parent / "voix_catalogue.json"
CORRECTIONS = Path(__file__).parent / "voix_corrections.json"  # tes corrections après écoute
AUTO = Path(__file__).parent / "voix_auto.json"


def merge_auto(fiche: dict, a: dict):
    """Ajoute les estimations des modèles à une fiche de voix.
    Sexe : vote entre le corpus (s'il le donne), le modèle (s'il est assez sûr) et la hauteur ;
    « sûr » seulement si les indices concordent (le modèle seul : 88 % d'accord avec les corpus)."""
    fiche["qualite_auto"] = a.get("qualite_auto")
    if a.get("clarte") is not None:
        fiche["clarte"] = a["clarte"]            # part des mots bien compris (Whisper), 0 à 1
    if a.get("age_estime"):
        fiche["age"], fiche["age_source"] = a["age_estime"], f"estimé ({a.get('age_auto')} ans)"
    votes = []
    if fiche.get("sexe_source") == "jeu de données":
        votes.append(fiche["sexe"])
    if a.get("sexe_auto") in ("F", "M") and a.get("sexe_auto_p", 0) >= 0.7:
        votes.append(a["sexe_auto"])
    if fiche.get("hauteur"):
        votes.append("M" if fiche["hauteur"] < 165 else "F")
    if len(votes) >= 2:
        best = max(set(votes), key=votes.count)
        unanime = votes.count(best) == len(votes)
        changed = best != fiche.get("sexe")
        fiche["sexe"] = best
        fiche["sexe_sur"] = unanime or (votes.count(best) >= 2 and a.get("sexe_auto_p", 0) >= 0.9)
        fiche["sexe_source"] = "corpus + modèle + hauteur" if len(votes) == 3 else "modèle + hauteur"
        if changed and fiche.get("hauteur"):
            f0 = fiche["hauteur"]
            lo, hi = (105, 135) if best == "M" else (175, 220)
            fiche["registre"] = "grave" if f0 < lo else "aigu" if f0 > hi else "moyen"


MAX_TEXT = 600                       # la page envoie une phrase à la fois
NAME_RE = re.compile(r"^[\w\-]{1,64}$")


# Pocket TTS ne coupe le texte qu'aux fins de phrase et saute des mots au-delà d'environ
# 50 jetons (~130 caractères) : « Tu savais que le zaap d'Astrub était connecté à une cité
# lointaine habitée par des Crocodailles invisibles qui aiment la chair fraîche ? » perdait
# des mots. Les phrases trop longues sont donc coupées avant : aux virgules d'abord, sinon
# devant un mot de liaison, sinon au blanc le plus proche du milieu.
MAX_PIECE = 115
_LIAISON = re.compile(r"\s(?=(?:qui|que|qu'|dont|où|et|mais|ou|car|donc|pour|parce|lorsque|quand|si|comme|avec|sans)\b)", re.I)


def split_long(text: str, limit: int = MAX_PIECE) -> list[tuple[str, bool]]:
    """Découpe en morceaux de `limit` caractères au plus. Chaque morceau dit s'il finit
    une phrase ou une proposition (pause plus longue après)."""
    out: list[tuple[str, bool]] = []
    for sent in re.findall(r"[^.!?…]+(?:[.!?…]+[»\"')\]]*|$)", text):
        sent = sent.strip()
        if sent:
            _cut(sent, limit, out)
    return out


def _cut(t: str, limit: int, out: list) -> None:
    if len(t) <= limit:
        out.append((t, True)); return
    mid = len(t) / 2
    cand = [m.end() for m in re.finditer(r"[,;:]\s", t)]               # virgules
    if not cand:
        cand = [m.start() for m in _LIAISON.finditer(t)]                # mots de liaison
    cand = [c for c in cand if 15 <= c <= len(t) - 15]
    if not cand:
        cand = [m.start() for m in re.finditer(r"\s", t) if 15 <= m.start() <= len(t) - 15]
    if not cand:
        out.append((t, True)); return
    c = min(cand, key=lambda c: abs(c - mid))
    _cut(t[:c].strip(), limit, out)
    _cut(t[c:].strip(), limit, out)


class Engine:
    def __init__(self, language: str, quantize: bool):
        t = time.time()
        self.model = TTSModel.load_model(language=language, quantize=quantize)
        self.language = language
        self.voices = {}
        self.lock = threading.Lock()  # une génération à la fois
        self.notes_lock = threading.Lock()
        print(f"Modèle « {language} » chargé en {time.time() - t:.1f} s (quantifié : {quantize}).")
        self.cloning = self._check_cloning()
        self.piper = PiperBank()
        if self.piper.voices:
            print(f"Piper : {len(self.piper.voices)} voix françaises.")

    def _check_cloning(self) -> bool:
        """Les voix enregistrées (CML-TTS, fichiers perso) exigent le modèle avec clonage."""
        try:
            self.voices["fr-01"] = self.model.get_state_for_audio_prompt(CML_VOICES["fr-01"])
            print(f"Clonage de voix disponible : {len(CML_VOICES)} voix françaises libres ajoutées.")
            return True
        except Exception:
            print("Clonage de voix indisponible : seules les voix du catalogue sont proposées.\n"
                  "  Pour les 35 voix françaises libres : accepter les conditions sur\n"
                  "  https://huggingface.co/kyutai/pocket-tts puis lancer « hf auth login ».")
            return False

    def voice_names(self):
        names = list(PRESET_VOICES)
        if self.cloning:
            own = sorted({p.stem for p in VOICES_DIR.glob("*") if p.suffix in (".wav", ".safetensors")})
            names += [n for n in own if n not in PRESET_VOICES and n not in CML_VOICES] + list(CML_VOICES)
        return names + self.piper.names()

    def save_notes(self, name: str, notes: dict) -> dict:
        """Notes d'écoute d'une voix (atelier de la page), fusionnées dans voix_corrections.json.
        Champs : sexe F/M, age jeune/adulte/âgé, qualite 1..5, exclue true/false ; null efface."""
        if name not in self.voice_names():
            raise KeyError(name)
        allowed = {"sexe": {"F", "M"}, "age": {"jeune", "adulte", "âgé"},
                   "qualite": {1, 2, 3, 4, 5}, "exclue": {True, False}}
        clean = {}
        for k, v in notes.items():
            if k not in allowed or (v is not None and v not in allowed[k]):
                raise ValueError(k)
            clean[k] = v
        with self.notes_lock:
            try:
                fixes = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                fixes = {}
            entry = fixes.get(name, {})
            for k, v in clean.items():
                if v is None:
                    entry.pop(k, None)
                else:
                    entry[k] = v
            if entry:
                fixes[name] = entry
            else:
                fixes.pop(name, None)
            tmp = CORRECTIONS.with_suffix(".tmp")
            tmp.write_text(json.dumps(fixes, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
            tmp.replace(CORRECTIONS)
        return entry

    def voice_info(self):
        """Fiches des voix disponibles : sexe, hauteur médiane (Hz), moteur, licence."""
        try:
            cat = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cat = {}
        try:  # ex. {"marius": {"sexe": "M"}, "piper-mls-123": {"exclue": true}}
            fixes = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            fixes = {}
        try:  # notes automatiques (notes_auto.py) : qualité, âge, sexe estimés par des modèles
            auto = json.loads(AUTO.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            auto = {}
        info = {}
        for n in self.voice_names():
            fiche = dict(cat.get(n, {}))
            a = auto.get(n)
            if fiche and isinstance(a, dict):
                merge_auto(fiche, a)
            if isinstance(fixes.get(n), dict):
                fiche.update(fixes[n])
                if "age" in fixes[n]:
                    fiche["age_source"] = "noté à l'écoute"
                if "sexe" in fixes[n]:
                    fiche.update(sexe_source="corrigé à l'écoute", sexe_sur=True)
                    f0 = fiche.get("hauteur") or 0
                    if f0:  # registre recalculé avec les seuils du sexe corrigé (comme catalogue.py)
                        lo, hi = (105, 135) if fiche["sexe"] == "M" else (175, 220)
                        fiche["registre"] = "grave" if f0 < lo else "aigu" if f0 > hi else "moyen"
            if fiche:
                info[n] = fiche
        return info

    def voice_state(self, name: str):
        if name in self.voices:
            return self.voices[name]
        if not NAME_RE.match(name):
            raise KeyError(name)
        if name in PRESET_VOICES:
            prompt = name
        elif not self.cloning:
            raise KeyError(name)
        elif name in CML_VOICES:
            prompt = CML_VOICES[name]
        else:
            files = [p for p in VOICES_DIR.glob(name + ".*") if p.suffix in (".wav", ".safetensors")]
            if not files:
                raise KeyError(name)
            prompt = str(files[0])
        state = self.model.get_state_for_audio_prompt(prompt)
        self.voices[name] = state
        return state

    def synthesize(self, text: str, voice: str) -> bytes:
        if voice in self.piper.voices:
            with self.lock:
                return self.piper.synthesize(text, voice)
        pieces = split_long(text)
        sr = self.model.sample_rate
        parts = []
        with self.lock:
            state = self.voice_state(voice)
            for i, (piece, _) in enumerate(pieces or [(text, True)]):
                if i:
                    parts.append(np.zeros(int(sr * 0.12), dtype=np.float32))
                parts.append(self.model.generate_audio(state, piece).numpy())
        audio = np.concatenate(parts)
        pcm = (np.clip(audio, -1.0, 1.0) * 32767).astype(np.int16)
        buf = io.BytesIO()
        scipy.io.wavfile.write(buf, sr, pcm)
        return buf.getvalue()


def make_handler(engine: Engine, hotkeys: "Hotkeys | None" = None):
    class Handler(BaseHTTPRequestHandler):
        def _cors(self) -> bool:
            origin = self.headers.get("Origin")
            if origin in ALLOWED_ORIGINS:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Vary", "Origin")
                return True
            return origin is None  # outils locaux (curl, tests) sans en-tête Origin

        def _json(self, code: int, data):
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self._cors()  # sans en-tête CORS, le navigateur d'une autre origine ne peut pas lire la réponse
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def _events(self):
            """Flux d'événements : un message par appui sur un raccourci global."""
            if self.headers.get("Origin") not in ALLOWED_ORIGINS | {None}:
                return self._json(403, {"error": "origine refusée"})
            if hotkeys is None:
                return self._json(404, {"error": "raccourcis désactivés"})
            q = hotkeys.subscribe()
            try:   # une page fermée en pleine réponse ne doit pas laisser de trace d'erreur
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(b": ok\n\n"); self.wfile.flush()
                while True:
                    try:
                        msg = f"data: {q.get(timeout=3)}\n\n"
                    except queue.Empty:
                        msg = ": ping\n\n"            # garde la connexion ouverte et repère vite une page fermée
                    self.wfile.write(msg.encode()); self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                pass
            finally:
                hotkeys.unsubscribe(q)

        def _host_ok(self) -> bool:
            """Bloque le « DNS rebinding » : un site tiers qui se ferait passer pour 127.0.0.1."""
            host = (self.headers.get("Host") or "").lower()
            if host.rsplit(":", 1)[0] in ("127.0.0.1", "localhost", "[::1]"):
                return True
            self._json(403, {"error": "hôte refusé"})
            return False

        def do_GET(self):
            if not self._host_ok():
                return
            if self.path == "/events":
                return self._events()
            if self.path == "/voices":
                self._json(200, {"engine": "pocket-tts", "language": engine.language,
                                 "voices": engine.voice_names(), "default": PRESET_VOICES[0],
                                 "info": engine.voice_info()})
            else:
                self._json(404, {"error": "introuvable"})

        def do_POST(self):
            if not self._host_ok():
                return
            if self.path not in ("/tts", "/hotkeys", "/pnj", "/voix-notes"):
                return self._json(404, {"error": "introuvable"})
            origin = self.headers.get("Origin")
            if origin is not None and origin not in ALLOWED_ORIGINS:
                return self._json(403, {"error": "origine refusée"})
            if self.path == "/hotkeys":
                return self._set_hotkeys()
            if self.path == "/pnj":
                return self._pnj()
            if self.path == "/voix-notes":
                return self._voice_notes()
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 8000:
                    return self._json(413, {"error": "requête trop longue"})
                data = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(data, dict):
                    raise ValueError
                text = str(data.get("text", "")).strip()
                voice = str(data.get("voice") or PRESET_VOICES[0])
                if not text or len(text) > MAX_TEXT:
                    return self._json(400, {"error": f"texte vide ou plus long que {MAX_TEXT} caractères"})
                t = time.time()
                wav = engine.synthesize(text, voice)
                print(f"{voice} : {len(text)} caractères en {time.time() - t:.1f} s")
            except KeyError:
                return self._json(400, {"error": "voix inconnue"})
            except (ValueError, json.JSONDecodeError):
                return self._json(400, {"error": "requête invalide"})
            except Exception as e:  # erreur du moteur : la page repassera sur le navigateur
                print(f"Erreur de synthèse ({voice}) : {e}")
                return self._json(503, {"error": "synthèse impossible"})
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(wav)))
            self.end_headers()
            self.wfile.write(wav)

        def _voice_notes(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 2000:
                    return self._json(413, {"error": "requête trop longue"})
                data = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(data, dict):
                    raise ValueError
                entry = engine.save_notes(str(data.get("voix", "")), dict(data.get("notes") or {}))
            except KeyError:
                return self._json(400, {"error": "voix inconnue"})
            except (ValueError, TypeError, json.JSONDecodeError):
                return self._json(400, {"error": "note invalide"})
            return self._json(200, {"voix": data["voix"], "notes": entry,
                                    "fiche": engine.voice_info().get(data["voix"], {})})

        def _pnj(self):
            """Fiche du PNJ (données du jeu) et texte exact du message lu par l'OCR."""
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 8000:
                    return self._json(413, {"error": "requête trop longue"})
                data = json.loads(self.rfile.read(length) or b"{}")
                nom = str(data.get("nom") or "")[:80]
                texte = str(data.get("texte") or "")[:2000]
            except (ValueError, json.JSONDecodeError, AttributeError):
                return self._json(400, {"error": "requête invalide"})
            r = dofusdb.identify(nom, texte)
            if r.get("pnj") or r.get("message"):
                m = r.get("message")
                print(f"PNJ « {nom} » : {(r.get('pnj') or {}).get('sexe_detail', 'inconnu')}"
                      f"{', message exact trouvé' if m else ''} ({r['duree']} s)")
            return self._json(200, r)

        def _set_hotkeys(self):
            if hotkeys is None:
                return self._json(404, {"error": "raccourcis désactivés"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 1000:
                    return self._json(413, {"error": "requête trop longue"})
                data = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(data, dict):
                    raise ValueError
            except (ValueError, json.JSONDecodeError):
                return self._json(400, {"error": "requête invalide"})
            actifs, erreurs = hotkeys.set_bindings(data)
            if actifs:
                print("Raccourcis globaux : " + ", ".join(f"{a} = {c}" for a, c in actifs.items()))
            return self._json(200, {"supporte": hotkeys.supported, "actifs": actifs, "erreurs": erreurs})

        def log_message(self, *args):  # pas de journal à chaque requête
            pass

    return Handler


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)  # messages visibles tout de suite
    p = argparse.ArgumentParser(description="Serveur Pocket TTS local pour le prototype.")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--language", default="french", help="french (rapide) ou french_24l (meilleur, plus lent)")
    p.add_argument("--no-quantize", action="store_true", help="désactive la quantification int8 (plus lent)")
    args = p.parse_args()
    VOICES_DIR.mkdir(exist_ok=True)
    engine = Engine(args.language, quantize=not args.no_quantize)
    engine.voice_state(PRESET_VOICES[0])  # préchargement de la voix par défaut
    dofusdb.start_index()   # PNJ reconnus aussi d'après leurs messages
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(engine, Hotkeys()))
    server.daemon_threads = True  # les flux d'événements ouverts n'empêchent pas l'arrêt
    print(f"Pocket TTS prêt sur http://127.0.0.1:{args.port} (Ctrl+C pour arrêter).")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
