#!/usr/bin/env bash
# Pendant l'entraînement : à chaque nouveau checkpoint (tous les 10 passages), export ONNX et mesure
# de clarté. S'arrête dès que la voix passe 0,80 aux trois hauteurs (grave, normale, aiguë) en moyenne
# sur trois mesures : une seule mesure sur 4 phrases varie de ±0,05 d'un tirage à l'autre. Ou quand l'entraînement se termine.
#   bash entrainement-voix/surveiller.sh estelle
VOIX=$1; ICI="$(cd "$(dirname "$0")" && pwd)"; PROJET="$(dirname "$ICI")"
W=${W:-/c/Users/Josselin/Documents/voix-entrainement}; R=$W/runs/$VOIX/run/lightning_logs
O=$ICI/modeles/fr_FR-sylvestre_$VOIX-medium.onnx; vu=$(ls -t $R/*/checkpoints/epoch=*-val_mos=*.ckpt 2>/dev/null | head -1)  # déjà mesuré
while true; do
  CK=$(ls -t $R/*/checkpoints/epoch=*-val_mos=*.ckpt 2>/dev/null | head -1)
  if [ -n "$CK" ] && [ "$CK" != "$vu" ]; then
    vu=$CK; sleep 20
    CUDA_VISIBLE_DEVICES= PYTHONIOENCODING=utf-8 $W/.venv/Scripts/python.exe -m piper_tts.train.export_onnx --checkpoint "$CK" --output-file "$O.tmp.onnx" >/dev/null 2>&1
    cp $W/runs/$VOIX/config.json "$O.tmp.onnx.json"
    mesure() { (cd "$PROJET" && PYTHONIOENCODING=utf-8 tts-server/.venv/Scripts/python.exe tts-server/clarte_navigateur.py "sylvestre_$VOIX=$O.tmp.onnx" 2>&1 | grep -o "clarté [0-9.]*" | awk '{print $2}' | tr '\n' ' '); }
    M1=$(mesure); echo "$(date +%T) $(basename "$CK") : $M1"
    if [ "$(echo $M1 | wc -w)" = 3 ] && awk -v m="$M1" 'BEGIN{split(m,a," "); exit !(a[1]>=0.8 && a[2]>=0.8 && a[3]>=0.8)}'; then
      M2=$(mesure); M3=$(mesure)       # confirmation : moyenne de trois mesures, grave / normale / aiguë
      MOY=$(awk -v x="$M1 $M2 $M3" 'BEGIN{split(x,a," "); printf "%.3f %.3f %.3f", (a[1]+a[4]+a[7])/3, (a[2]+a[5]+a[8])/3, (a[3]+a[6]+a[9])/3}')
      echo "   confirmation : $M2 / $M3 -> moyenne $MOY"
      if awk -v m="$MOY" 'BEGIN{split(m,a," "); exit !(a[1]>=0.8 && a[2]>=0.8 && a[3]>=0.8)}'; then
        mv -f "$O.tmp.onnx" "$O"; mv -f "$O.tmp.onnx.json" "$O.json"; echo "SEUIL ATTEINT (moyenne $MOY) : $CK"; exit 0
      fi
    fi
  fi
  grep -q "max_epochs=.*reached" $W/runs/$VOIX/entrainement2.log 2>/dev/null && { echo "ENTRAÎNEMENT FINI"; exit 0; }
  sleep 120
done
