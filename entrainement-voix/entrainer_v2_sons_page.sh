#!/usr/bin/env bash
# Modèle v2 appris sur les SONS DE LA PAGE (docs/etude-voix-2026-12-25.md, pistes 2 et 8), à la place de l'étape
# « réunion + entraînement » de entrainer_groupe_v2.sh (qui, elle, referait les sons avec l'espeak de Python).
#   SONS_PAGE=1 A_BLANC=1 bash entrainement-voix/entrainer_v2_sons_page.sh   vérifications seulement (rien n'est appris)
#   SONS_PAGE=1 bash entrainement-voix/entrainer_v2_sons_page.sh             réunion, entraînement, export
# À lancer une fois la génération finie (voix-v2.ps1 « etat » : toutes les voix « fini »), jamais pendant.
# Relancer la même commande reprend l'entraînement de son dernier last.ckpt / pause.ckpt.
#
# Étapes :
# 1. voix finies, dans l'ordre de VOIX (= numéros du modèle : piper les donne dans l'ordre d'apparition) ; une voix
#    non finie arrête tout, sauf PARTIEL=1 (essai : les voix absentes du jeu de données dérivent, voir le LISEZ-MOI) ;
# 2. nettoyage et rattrapage (nettoyer_v2.py : pauses, souffle, attaques, volume, écrêtage, prises rattrapées par les
#    sons) : copies dans donnees/groupe-v2-propre/ (PROPRE=0 : audio brut de donnees/v2/) ; puis sons de la page
#    (sons_page_v2.js) : donnees/$NOM/metadata.csv « wav|voix|texte|numéros » ;
# 3. entraînement : --data.dataset_type phoneme_ids, cache neuf ($R/cache), validation 2 %, LR 1e-4, départ du modèle
#    v1 (warmstart), une sauvegarde toutes les 5 époques en plus de last / pause, graine fixe (même découpe
#    validation / apprentissage à chaque reprise) ;
# 4. export sous un NOUVEAU nom de fichier (piste 6 : les visiteurs qui reviennent ne gardent pas la v1 en cache).
set -euo pipefail
[ "${SONS_PAGE:-0}" = 1 ] || { echo "SONS_PAGE=1 requis : ce script lance environ 3 jours de calcul (A_BLANC=1 pour vérifier seulement)."; exit 3; }
# EPOCHS : ~2 h 30 par époque pour ~20 000 phrases (v1 : 55 min pour 7 079) ; 30 époques depuis le modèle v1 ≈ 3 jours.
# À fixer avant le premier lancement : la pente du taux d'apprentissage en dépend. Choisir ensuite la meilleure
# sauvegarde (une toutes les 5 époques) au banc d'écoute (tts-server/cache/banc-page/README.md).
NOM=${NOM:-groupe-v2-sons-page}; EPOCHS=${EPOCHS:-30}; LR=${LR:-1e-4}; VALID=${VALID:-0.02}; TOUS_LES=${TOUS_LES:-5}
GRAINE=${GRAINE:-1234}; CIBLE_MIN=${CIBLE_MIN:-90}; A_BLANC=${A_BLANC:-0}; PARTIEL=${PARTIEL:-0}
ANCIENNES=${ANCIENNES:-}    # « memes-sons » : voir sons_page_v2.js --anciennes
PROPRE=${PROPRE:-1}         # 1 : audio nettoyé (nettoyer_v2.py) ; 0 : audio brut
# Même ordre que entrainer_groupe_v2.sh et voix-v2.ps1 : ne jamais le changer (places du modèle v1).
VOIX=${VOIX:-"javert fr-07 fr-35 fr-11 fr-10 fr-29 fr-23 fr-26 fr-32 fr-20 fr-21 fr-06 fr-19 fr-04"}
ICI="$(cd "$(dirname "$0")" && pwd)"; PROJET="$(dirname "$ICI")"
W=${W:-/c/Users/Josselin/Documents/voix-entrainement}
VENV=$W/.venv/Scripts/python.exe
# Point de départ : le modèle publié sur le site (export du 21/12 19:54 = version_1/last.ckpt, 60 époques).
V1CK=${V1CK:-$W/runs/groupe/run/lightning_logs/version_1/checkpoints/last.ckpt}
SITE_CFG=$PROJET/prototype-ocr/voix/fr_FR-sylvestre_groupe-medium.onnx.json
R=$W/runs/$NOM
export PYTHONIOENCODING=utf-8 HF_HUB_OFFLINE=1
win() { cygpath -w "$1" 2>/dev/null || echo "$1"; }   # chemins Windows pour node et python

# 1. Voix finies (même règle que voix-v2.ps1 : 90 min gardées, ou « <voix> : N phrases » dans v2.log).
finie() {
  local d=$ICI/donnees/v2/$1
  [ -f "$d/metadata.csv" ] || return 1
  awk -F'\t' -v c="$CIBLE_MIN" '{s+=$2} END{exit !(s>=c*60)}' "$d/durees.tsv" 2>/dev/null && return 0
  grep -Eq "^  $1 : [0-9]+ phrases" "$ICI/v2.log" 2>/dev/null
}
PRETES=(); MANQUE=""
for v in $VOIX; do
  if finie "$v"; then
    [ -z "$MANQUE" ] || { echo "$v est finie mais $MANQUE ne l'est pas : les numéros des voix seraient décalés. Arrêt."; exit 1; }
    PRETES+=("$v")
  else MANQUE=${MANQUE:-$v}; fi
done
N=${#PRETES[@]}; TOUTES=$(echo $VOIX | wc -w)
[ "$N" -gt 0 ] || { echo "Aucune voix finie."; exit 1; }
if [ "$N" -lt "$TOUTES" ]; then
  echo "Voix finies : ${PRETES[*]} ($N sur $TOUTES ; $MANQUE pas finie)."
  [ "$PARTIEL" = 1 ] || [ "$A_BLANC" = 1 ] || { echo "Les places des voix absentes dériveraient (voix de la page abîmées) : PARTIEL=1 pour un essai seulement."; exit 1; }
fi
# Noms des places 1 et 11 gardés (charles, estelle) : la page cherche la voix par son nom.
set -- $VOIX
NOMS=${NOMS:-"$2=charles ${12}=estelle"}

# 2. Vérifications : table des sons de la page = table de piper1-gpl (le config.json écrit par l'entraînement la reprend),
#    point de départ présent, cache neuf au premier lancement.
"$VENV" -I - "$(win "$SITE_CFG")" <<'PY'
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
from piper_tts.phoneme_ids import DEFAULT_PHONEME_ID_MAP as D
m = json.load(open(sys.argv[1], encoding="utf-8"))["phoneme_id_map"]
d = {k: (v if isinstance(v, list) else [v]) for k, v in D.items()}
if m != d:
    sys.exit("La table de sons du site diffère de celle de piper1-gpl : passer --data.phonemes_path. Arrêt.")
print(f"Table des sons : identique à celle du site ({len(m)} sons).")
PY
[ -f "$V1CK" ] || { echo "Point de départ introuvable : $V1CK"; exit 1; }
LAST=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt "$R"/run/lightning_logs/*/checkpoints/pause.ckpt 2>/dev/null | head -1 || true)
if [ -z "$LAST" ] && [ -n "$(ls -A "$R/cache" 2>/dev/null)" ] && [ "$A_BLANC" != 1 ]; then
  echo "$R/cache n'est pas vide alors qu'aucun entraînement n'a commencé : le vider (sons d'un autre essai). Arrêt."; exit 1
fi

# 3. Sons de la page et réunion (voix dans l'ordre, noms des places).
SORTIE=$ICI/donnees/sons-page-v2
if [ "$PROPRE" = 1 ]; then
  # Reprenable : un wav déjà nettoyé avec les mêmes réglages n'est pas refait.
  "$PROJET/tts-server/.venv/Scripts/python.exe" "$(win "$ICI/nettoyer_v2.py")" "${PRETES[@]}"
  SOURCE=(--source propre)
else SOURCE=(); fi
node "$(win "$ICI/sons_page_v2.js")" --sortie "$(win "$SORTIE")" "${SOURCE[@]}" --reunir "$NOM" --noms "$NOMS" ${ANCIENNES:+--anciennes "$ANCIENNES"} "${PRETES[@]}"
META=$ICI/donnees/$NOM/metadata.csv
# Contrôle du fichier : 4 colonnes, numéros entiers < 256, commence par ^ (1) et finit par $ (2), wav présent.
awk -F'|' -v base="$ICI/donnees" '
  NF != 4 { print "ligne " NR " : " NF " colonnes"; bad++ ; next }
  { n = split($4, a, " "); if (a[1] != 1 || a[n] != 2) { print "ligne " NR " : ^ ou $ manquant"; bad++ }
    for (i = 1; i <= n; i++) if (a[i] !~ /^[0-9]+$/ || a[i] + 0 > 255) { print "ligne " NR " : numéro " a[i]; bad++; break }
    if ((getline x < (base "/" $1)) < 0) { print "ligne " NR " : wav absent " $1; bad++ } else close(base "/" $1) }
  END { if (bad) exit 1; print NR " lignes contrôlées." }' "$META"

ARGS=(fit --seed_everything "$GRAINE"
  --data.voice_name "sylvestre-$NOM" --data.csv_path "$(win "$META")" --data.audio_dir "$(win "$ICI/donnees")"
  --data.dataset_type phoneme_ids --data.validation_split "$VALID"
  --model.sample_rate 22050 --model.num_speakers 16 --data.espeak_voice fr --data.cache_dir "$(win "$R/cache")"
  --data.config_path "$(win "$R/config.json")" --data.batch_size 6 --data.num_workers 0 --data.num_test_examples "$N"
  --model.learning_rate "$LR" --trainer.max_epochs "$EPOCHS" --trainer.check_val_every_n_epoch 1
  --trainer.callbacks+=ModelCheckpoint --trainer.callbacks.filename=pause --trainer.callbacks.every_n_train_steps="${PAS:-500}"
  --trainer.callbacks.save_top_k=1 --trainer.callbacks.enable_version_counter=false
  --trainer.callbacks+=ModelCheckpoint "--trainer.callbacks.filename=epoque-{epoch}" --trainer.callbacks.every_n_epochs="$TOUS_LES"
  --trainer.callbacks.save_top_k=-1 --trainer.callbacks.enable_version_counter=false
  --trainer.default_root_dir "$(win "$R/run")")
if [ -n "$LAST" ]; then DEPART=(--ckpt_path "$(win "$LAST")"); else DEPART=(--model.warmstart_ckpt "$(win "$V1CK")"); fi

if [ "$A_BLANC" = 1 ]; then
  # Lecture des options par piper1-gpl (rien n'est chargé ni appris), puis jeu de données sur 4 lignes par voix dans un cache
  # jetable (sons lus depuis le fichier, audio coupé, spectres) : vérifie le format sans carte graphique.
  "$VENV" -m piper_tts.train "${ARGS[@]}" "${DEPART[@]}" --print_config > "$ICI/donnees/$NOM/options.yaml"
  echo "Options lues par piper1-gpl : donnees/$NOM/options.yaml"
  grep -E "dataset_type|validation_split|learning_rate:|seed_everything|warmstart_ckpt|ckpt_path|every_n_epochs|filename|cache_dir" "$ICI/donnees/$NOM/options.yaml" | sed 's/^/  /'
  ESSAI=$(mktemp -d)
  awk -F'|' '++n[$2] <= 4' "$META" > "$ESSAI/metadata.csv"     # 4 lignes par voix, dans l'ordre
  "$VENV" -I - "$(win "$ESSAI")" "$(win "$ICI/donnees")" <<'PY'
import ctypes, sys, json
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import torch
torch.set_num_threads(4)
from piper_tts.train.vits.dataset import VitsDataModule
e = Path(sys.argv[1])
dm = VitsDataModule(csv_path=e / "metadata.csv", cache_dir=e / "cache", espeak_voice="fr", config_path=e / "config.json",
                    voice_name="essai", audio_dir=sys.argv[2], num_speakers=16, batch_size=2, validation_split=0.1,
                    num_test_examples=1, dataset_type="phoneme_ids")
dm.prepare_data(); dm.setup("fit")
lignes = [l.split("|") for l in (e / "metadata.csv").read_text(encoding="utf-8").splitlines()]
ok = 0
for u in dm.train_dataset.dataset.utts:
    ids = torch.load(u.phoneme_ids_path).tolist()
    ok += any(ids == [int(x) for x in l[3].split()] for l in lignes)
cfg = json.loads((e / "config.json").read_text(encoding="utf-8"))
print(f"Essai de chargement : {len(dm.train_dataset)} apprentissage, {len(dm.test_dataset)} test, {len(dm.val_dataset)} validation ; "
      f"numéros relus identiques au fichier : {ok}/{len(dm.train_dataset.dataset.utts)} ; voix : {cfg.get('speaker_id_map')}")
PY
  rm -rf "$ESSAI"
  echo "À blanc : rien n'a été appris."
  exit 0
fi

mkdir -p "$R"
echo "Entraînement sons de la page : ${PRETES[*]} ($N voix sur 16 places), $EPOCHS époques, LR $LR, validation $VALID, ${LAST:+reprise de $LAST}${LAST:-départ de $V1CK} $(date '+%d/%m %T')"
"$VENV" -m piper_tts.train "${ARGS[@]}" "${DEPART[@]}" >> "$R/entrainement.log" 2>&1

# 4. Export sous un nouveau nom (le .onnx v1 reste sur le site tant que la v2 n'a pas passé le banc d'écoute).
CK=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt | head -1)
OUT=$ICI/modeles/v2-sons-page; mkdir -p "$OUT"
"$VENV" -m piper_tts.train.export_onnx --checkpoint "$(win "$CK")" --output-file "$(win "$OUT/fr_FR-sylvestre_groupe-v2-medium.onnx")"
cp "$R/config.json" "$OUT/fr_FR-sylvestre_groupe-v2-medium.onnx.json"
echo "TERMINÉ $(date '+%d/%m %T') : $OUT/fr_FR-sylvestre_groupe-v2-medium.onnx (choisir l'époque au banc d'écoute, pas sur val_mos)"
