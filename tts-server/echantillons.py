"""Génère un court échantillon de chaque voix, pour choisir à l'oreille.

Lancer depuis le dossier du projet :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\echantillons.py
Les fichiers vont dans tts-server/echantillons/ (exclu de git).
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import server  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

PHRASE = "Rêve le monde, mortel. Ignore ce pâle reflet que l'on nomme réalité."
out = Path(__file__).parent / "echantillons"
out.mkdir(exist_ok=True)

engine = server.Engine("french", quantize=True)
names = sys.argv[1:] or engine.voice_names()
ok = 0
for name in names:
    t = time.time()
    try:
        (out / f"{name}.wav").write_bytes(engine.synthesize(PHRASE, name))
        ok += 1
        print(f"{name} : {time.time() - t:.1f} s")
    except Exception as e:  # une voix en échec ne bloque pas les autres
        print(f"{name} : ÉCHEC ({e})")
print(f"{ok}/{len(names)} échantillons dans {out}")
