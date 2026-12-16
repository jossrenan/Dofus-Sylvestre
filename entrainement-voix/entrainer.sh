#!/usr/bin/env bash
# Entraîne une voix Piper à partir du corpus de generer.py, puis l'exporte et mesure sa clarté.
#   bash entrainement-voix/entrainer.sh estelle 250
# Demande : l'environnement d'entraînement (voir LISEZ-MOI.md) dans $VENV, le checkpoint français
# siwis medium dans $BASE (rhasspy/piper-checkpoints, CC BY 4.0).
set -e
VOIX=$1; EPOCHS=${2:-250}
ICI="$(cd "$(dirname "$0")" && pwd)"; PROJET="$(dirname "$ICI")"
W=${W:-/c/Users/Josselin/Documents/voix-entrainement}
VENV=$W/.venv/Scripts/python.exe; BASE=$W/base/siwis.ckpt
D=$ICI/donnees/$VOIX; R=$W/runs/$VOIX
mkdir -p "$R"
# attendre la fin de la génération du corpus
while ! (grep -q "^FIN" "$ICI/generer_${VOIX}_0.log" && grep -q "^FIN" "$ICI/generer_${VOIX}_1.log"); do sleep 60; done
echo "Corpus : $(wc -l < "$D/metadata.csv") phrases. Entraînement ($EPOCHS époques)… $(date +%T)"
PYTHONIOENCODING=utf-8 "$VENV" -m piper_tts.train fit \
  --data.voice_name "sylvestre-$VOIX" --data.csv_path "$D/metadata.csv" --data.audio_dir "$D/wav" \
  --model.sample_rate 22050 --data.espeak_voice fr --data.cache_dir "$R/cache" --data.config_path "$R/config.json" \
  --data.batch_size 12 --data.num_workers 0 --data.num_test_examples 5 \
  --model.warmstart_ckpt "$BASE" --trainer.max_epochs "$EPOCHS" --trainer.check_val_every_n_epoch 10 \
  --trainer.default_root_dir "$R/run" > "$R/entrainement.log" 2>&1
CK=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt "$R"/run/lightning_logs/*/checkpoints/*.ckpt 2>/dev/null | head -1)
echo "Fin de l'entraînement $(date +%T) : $CK"
OUT=$ICI/modeles; mkdir -p "$OUT"
PYTHONIOENCODING=utf-8 "$VENV" -m piper_tts.train.export_onnx --checkpoint "$CK" --output-file "$OUT/fr_FR-sylvestre_$VOIX-medium.onnx"
cp "$R/config.json" "$OUT/fr_FR-sylvestre_$VOIX-medium.onnx.json"
cd "$PROJET" && PYTHONIOENCODING=utf-8 tts-server/.venv/Scripts/python.exe tts-server/clarte_navigateur.py "sylvestre_$VOIX=$OUT/fr_FR-sylvestre_$VOIX-medium.onnx" 2>&1 | grep "clarté"
echo "TERMINÉ $(date +%T)"
