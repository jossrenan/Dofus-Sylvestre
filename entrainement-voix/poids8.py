# Usage : python poids8.py modele.onnx modele8.onnx (paquet onnx). Essayé le 25/12/2026 puis écarté : pas meilleur que le modèle complet.
# Ne pas utiliser onnxruntime.quantization.quantize_dynamic : modèle plus petit aussi, mais 1,7 fois plus lent dans le navigateur.
# Poids rangés en 8 bits (par canal) + DequantizeLinear : téléchargement réduit, calcul toujours en 32 bits.
import sys, numpy as np, onnx
from onnx import numpy_helper, helper
m = onnx.load(sys.argv[1]); g = m.graph
print("opset", [(o.domain, o.version) for o in m.opset_import])
inits = {i.name: i for i in g.initializer}
nouveaux, noeuds, gardes = [], [], 0
for name, init in list(inits.items()):
    w = numpy_helper.to_array(init)
    if w.dtype != np.float32 or w.size < 4096 or w.ndim < 2: continue
    ax = 0
    mx = np.abs(w).reshape(w.shape[0], -1).max(1); mx[mx == 0] = 1e-8
    sc = (mx / 127).astype(np.float32)
    q = np.clip(np.round(w / sc.reshape([-1] + [1] * (w.ndim - 1))), -127, 127).astype(np.int8)
    g.initializer.remove(init)
    nouveaux += [numpy_helper.from_array(q, name + "_q8"), numpy_helper.from_array(sc, name + "_sc"),
                 numpy_helper.from_array(np.zeros(len(sc), np.int8), name + "_zp")]
    noeuds.append(helper.make_node("DequantizeLinear", [name + "_q8", name + "_sc", name + "_zp"], [name], axis=ax, name=name + "_dq"))
    gardes += w.size
g.initializer.extend(nouveaux)
for n in reversed(noeuds): g.node.insert(0, n)
onnx.save(m, sys.argv[2]); print("poids passés en 8 bits :", gardes)
