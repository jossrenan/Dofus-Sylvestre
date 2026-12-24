#!/usr/bin/env bash
# Modèle v2 (docs/plan-voix-v2.md, corpus_v2.md) : enregistrements v2 de chaque voix (generer_v2.py), réunion
# (assembler.py), entraînement repris du modèle v1 (mêmes 16 places, mêmes numéros), export ONNX.
#   bash entrainement-voix/entrainer_groupe_v2.sh                       (génération puis entraînement)
#   ETAPE=generation bash entrainement-voix/entrainer_groupe_v2.sh      (seulement les enregistrements)
#   ETAPE=entrainement bash entrainement-voix/entrainer_groupe_v2.sh    (seulement réunion + entraînement + export)
# Peut être arrêté (Ctrl+C, ou en arrêtant les python.exe) et relancé à tout moment avec la même commande : la
# génération saute les lignes déjà gardées ou rejetées, l'entraînement reprend de son dernier last.ckpt.
set -e
NOM=${NOM:-groupe-v2}; EPOCHS=${EPOCHS:-50}
# Ordre = numéros du modèle : Charles (1) -> fr-07, Estelle (11) -> fr-06, puis deux des 4 places libres : fr-19 (12) et
# fr-04 (13) ; ne jamais changer l'ordre. 14 voix sur 16 (7 hommes, 7 femmes), 2 places libres. Décidé le 24/12 :
# fr-08, la plus faible sur les sons visés (51/63), est écartée.
VOIX=${VOIX:-"javert fr-07 fr-35 fr-11 fr-10 fr-29 fr-23 fr-26 fr-32 fr-20 fr-21 fr-06 fr-19 fr-04"}
P=${P:-3}                 # processus par voix (~1,9 Go de mémoire chacun ; 4 ne va pas plus vite, mesuré le 24/12)
THREADS=${THREADS:-4}     # fils de calcul de Whisper par processus
CIBLE_MIN=${CIBLE_MIN:-90}
ETAPE=${ETAPE:-tout}
ICI="$(cd "$(dirname "$0")" && pwd)"; PROJET="$(dirname "$ICI")"
W=${W:-/c/Users/Josselin/Documents/voix-entrainement}
VENV=$W/.venv/Scripts/python.exe; PY=$PROJET/tts-server/.venv/Scripts/python.exe
# Point de départ : le modèle publié sur le site (export du 21/12 19:54 = version_1/last.ckpt, 60 époques).
V1CK=${V1CK:-$W/runs/groupe/run/lightning_logs/version_1/checkpoints/last.ckpt}
R=$W/runs/$NOM; mkdir -p "$R"
export PYTHONIOENCODING=utf-8 HF_HUB_OFFLINE=1 CIBLE_MIN THREADS

# 1. Enregistrements : P processus par voix se partagent les lignes ; une voix s'arrête à CIBLE_MIN minutes gardées.
voix_finie() {
  local d=$ICI/donnees/v2/$1
  [ -f "$d/durees.tsv" ] && awk -F'\t' -v c="$CIBLE_MIN" '{s+=$2} END{exit !(s>=c*60)}' "$d/durees.tsv" && return 0
  for i in $(seq 0 $((P - 1))); do grep -q "^FIN" "$ICI/generer_v2_${1}_$i.log" 2>/dev/null || return 1; done
}
if [ "$ETAPE" != entrainement ]; then
  cd "$ICI"
  for v in $VOIX; do
    voix_finie "$v" && continue
    echo "Enregistrements de $v ($P processus)… $(date '+%d/%m %T')"
    for i in $(seq 0 $((P - 1))); do "$PY" generer_v2.py "$v" $i $P >> "generer_v2_${v}_$i.log" 2>&1 & done
    wait
    # processus arrêtés (coupure, Stop-Process) : ne pas passer à la voix suivante ni à l'entraînement
    voix_finie "$v" || { echo "  $v interrompue $(date '+%d/%m %T') : relancer la même commande pour reprendre."; exit 1; }
    echo "  $v : $(grep -c . "$ICI/donnees/v2/$v/metadata.csv") phrases, $(awk -F'\t' '{s+=$2} END{printf "%.1f", s/60}' "$ICI/donnees/v2/$v/durees.tsv") min gardées $(date '+%d/%m %T')"
  done
  [ "$ETAPE" = generation ] && exit 0
fi

for v in $VOIX; do
  voix_finie "$v" || [ "${FORCE:-0}" = 1 ] || { echo "Enregistrements de $v pas finis : ETAPE=generation d'abord (FORCE=1 pour passer outre)."; exit 1; }
done

# 2. Réunion : donnees/groupe-v2/metadata.csv, chemins relatifs à donnees/ (v2/<voix>/wav/…).
# Noms des places dans le modèle (speaker_id_map) : la page cherche la voix par son nom (« groupe-charles » ->
# speaker_id_map.charles) et prend la voix 0 sans erreur si le nom manque. Par défaut, les voix des places 1 et 11
# (fr-07 et fr-06, ou celles mises à leur place dans VOIX) gardent les noms charles et estelle : le modèle v2 se met
# à la place de v1 sans changer la page (sa fiche, elle, est à revoir : licence CML-TTS, clarté, âge).
# NOMS=" " : vrais noms (fr-07, fr-06), à faire avec le changement de la page.
set -- $VOIX
SOURCE=v2 NOMS="${NOMS:-$2=charles ${12}=estelle}" "$PY" "$ICI/assembler.py" "$NOM" $VOIX
N=$(echo $VOIX | wc -w)

# 3. Entraînement. Premier lancement : départ du modèle v1 (--model.warmstart_ckpt : tous les poids, voix comprises,
#    optimiseur neuf, taux d'apprentissage ramené de 2e-4 à 5 % sur EPOCHS époques). Relance : reprise de last.ckpt.
# pause.ckpt : écrit toutes les PAS étapes (~20 min) en plus de last.ckpt (fin d'époque, ~1 h 45) : une pause ne perd
# que les 20 dernières minutes. On reprend du plus récent des deux.
LAST=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt "$R"/run/lightning_logs/*/checkpoints/pause.ckpt 2>/dev/null | head -1 || true)
if [ -n "$LAST" ]; then DEPART=(--ckpt_path "$LAST"); else DEPART=(--model.warmstart_ckpt "$V1CK"); fi
echo "Entraînement : $N voix sur 16 places, $EPOCHS époques, ${LAST:+reprise de $LAST}${LAST:-départ de $V1CK} $(date '+%d/%m %T')"
"$VENV" -m piper_tts.train fit \
  --data.voice_name "sylvestre-$NOM" --data.csv_path "$ICI/donnees/$NOM/metadata.csv" --data.audio_dir "$ICI/donnees" \
  --model.sample_rate 22050 --model.num_speakers 16 --data.espeak_voice fr --data.cache_dir "$R/cache" \
  --data.config_path "$R/config.json" --data.batch_size 6 --data.num_workers 0 --data.num_test_examples "$N" \
  ${LR:+--model.learning_rate "$LR"} --trainer.max_epochs "$EPOCHS" --trainer.check_val_every_n_epoch 1 \
  --trainer.callbacks+=ModelCheckpoint --trainer.callbacks.filename=pause --trainer.callbacks.every_n_train_steps="${PAS:-500}" \
  --trainer.callbacks.save_top_k=1 --trainer.callbacks.enable_version_counter=false \
  --trainer.default_root_dir "$R/run" "${DEPART[@]}" >> "$R/entrainement.log" 2>&1

# 4. Export (v1 reste dans modeles/v1 et sur le site tant que v2 n'a pas passé les bancs d'écoute).
CK=$(ls -t "$R"/run/lightning_logs/*/checkpoints/last.ckpt | head -1)
OUT=$ICI/modeles/v2; mkdir -p "$OUT"
"$VENV" -m piper_tts.train.export_onnx --checkpoint "$CK" --output-file "$OUT/fr_FR-sylvestre_groupe-medium.onnx"
cp "$R/config.json" "$OUT/fr_FR-sylvestre_groupe-medium.onnx.json"
echo "TERMINÉ $(date '+%d/%m %T') : $OUT/fr_FR-sylvestre_groupe-medium.onnx"
