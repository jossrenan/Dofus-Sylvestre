#!/usr/bin/env bash
# Un seul modèle Piper pour plusieurs voix maison : corpus de chaque voix (generer.py), réunion (assembler.py),
# entraînement à plusieurs voix depuis siwis, puis export ONNX.
#   bash entrainement-voix/entrainer_groupe.sh            (11 voix + Estelle, 60 époques)
# Peut être arrêté et relancé à tout moment : la génération saute les phrases déjà faites, l'entraînement
# reprend depuis son dernier point de sauvegarde (last.ckpt).
set -e
NOM=${NOM:-groupe}; EPOCHS=${EPOCHS:-60}
VOIX=${VOIX:-"javert charles fr-35 fr-11 fr-10 fr-29 fr-23 fr-26 fr-32 fr-20 fr-21"}
ICI="$(cd "$(dirname "$0")" && pwd)"; PROJET="$(dirname "$ICI")"
W=${W:-/c/Users/Josselin/Documents/voix-entrainement}
VENV=$W/.venv/Scripts/python.exe; BASE=$W/base/siwis.ckpt; PY=$PROJET/tts-server/.venv/Scripts/python.exe
R=$W/runs/$NOM; mkdir -p "$R"
export PYTHONIOENCODING=utf-8

# 1. Corpus : Pocket lit les phrases avec chaque voix, Whisper vérifie (3 processus par voix).
cd "$ICI"
P=${P:-3}                                   # processus par voix
for v in $VOIX; do
  fini=1; for i in $(seq 0 $((P - 1))); do grep -q "^FIN" "generer_${v}_$i.log" 2>/dev/null || fini=0; done
  [ $fini = 1 ] && continue
  echo "Corpus de $v… $(date '+%d/%m %T')"
  for i in $(seq 0 $((P - 1))); do "$PY" generer.py "$v" $i $P > "generer_${v}_$i.log" 2>&1 & done
  wait
done
# Estelle (corpus déjà fait, voix à part) est ajoutée à la réunion, en dernier : les numéros de voix suivent
# l'ordre d'apparition, donc une voix ajoutée plus tard doit toujours venir en fin de liste.
AJOUT=${AJOUT-estelle}
"$PY" assembler.py "$NOM" $VOIX $AJOUT
N=$(echo $VOIX $AJOUT | wc -w)
# Places de voix : plus que de voix, pour pouvoir en ajouter plus tard en repartant de ce modèle
# (le nombre de places est figé à la création ; les places vides ne coûtent presque rien).
PLACES=${PLACES:-16}

# 2. Entraînement à plusieurs voix (reprise si un point de sauvegarde existe).
# Validation à chaque époque : Lightning n'écrit last.ckpt qu'après une validation (toutes les 5 époques,
# c'était jusqu'à 3 h 30 perdues en cas de coupure, vécu le 19/12).
LAST=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt 2>/dev/null | head -1 || true)
REPRISE=(); [ -n "$LAST" ] && REPRISE=(--ckpt_path "$LAST")
echo "Entraînement : $N voix sur $PLACES places, $EPOCHS époques ${LAST:+(reprise de $LAST)} $(date '+%d/%m %T')"
"$VENV" -m piper_tts.train fit \
  --data.voice_name "sylvestre-$NOM" --data.csv_path "$ICI/donnees/$NOM/metadata.csv" --data.audio_dir "$ICI/donnees" \
  --model.sample_rate 22050 --model.num_speakers "$PLACES" --data.espeak_voice fr --data.cache_dir "$R/cache" \
  --data.config_path "$R/config.json" --data.batch_size 6 --data.num_workers 0 --data.num_test_examples "$N" \
  --model.warmstart_ckpt "$BASE" --trainer.max_epochs "$EPOCHS" --trainer.check_val_every_n_epoch 1 \
  --trainer.default_root_dir "$R/run" "${REPRISE[@]}" >> "$R/entrainement.log" 2>&1

# 3. Export.
CK=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt | head -1)
OUT=$ICI/modeles; mkdir -p "$OUT"
"$VENV" -m piper_tts.train.export_onnx --checkpoint "$CK" --output-file "$OUT/fr_FR-sylvestre_$NOM-medium.onnx"
cp "$R/config.json" "$OUT/fr_FR-sylvestre_$NOM-medium.onnx.json"
echo "TERMINÉ $(date '+%d/%m %T') : $OUT/fr_FR-sylvestre_$NOM-medium.onnx"
