# Phonèmes espeak (français) de l'outil de la voix, pour trier.mjs.
# Entrée : une liste JSON de textes ; sortie : la liste JSON de leurs phonèmes, dans le même ordre.
import io, json, sys, warnings
warnings.filterwarnings("ignore")
from piper.phonemize_espeak import EspeakPhonemizer

textes = json.load(io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8"))
e = EspeakPhonemizer()
sortie = ["".join("".join(x) for x in e.phonemize("fr", t)) if t else "" for t in textes]
sys.stdout.buffer.write(json.dumps(sortie, ensure_ascii=False).encode("utf-8"))
