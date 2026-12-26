// Sons de la page pour une liste de textes d'origine (prononcer(), piper-phonemize en WebAssembly de la page,
// retoucherSons) : sert à nettoyer_v2.py pour juger les prises par les sons (texte attendu et texte entendu par
// Whisper). Ne pas l'employer sur le texte de metadata.csv, déjà passé par prononcer() (voir sons_page_v2.js).
//   node entrainement-voix/sons_page_textes.js entree.json sortie.json     ([texte, …] -> [sons ou null, …])
// L'outil wasm garde de la mémoire à chaque appel et finit par planter (« Aborted », « null function ») : module
// recréé tous les 25 appels, et une fois de plus après une erreur.
"use strict";
const fs = require("fs"), path = require("path");
const R = path.join(__dirname, "..", "prototype-ocr") + "/";
const window = {};
new Function("window", fs.readFileSync(R + "voix/prononciation.js", "utf8"))(window);
const create = require(R + "lib/piper/piper_phonemize.js");
const textes = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));

(async () => {
  let phon = null, appels = 0;
  const neuf = async () => {
    phon = await create({ print: d => { phon.out = d; }, printErr: () => {}, locateFile: u => R + "lib/piper/" + u.split("/").pop() });
    appels = 0;
  };
  const sons = async (t, reprise = false) => {
    if (!String(t).trim()) return "";
    if (!phon || appels >= 25) await neuf();
    appels++; phon.out = null;
    try {
      phon.callMain(["-l", "fr", "--input", JSON.stringify([{ text: window.prononcer(t) }]), "--espeak_data", "/espeak-ng-data"]);
      return window.retoucherSons([].concat(...JSON.parse(phon.out).phonemes)).join("");
    } catch (e) { phon = null; return reprise ? null : sons(t, true); }
  };
  const out = [];
  for (const t of textes) out.push(await sons(t));
  fs.writeFileSync(process.argv[3], JSON.stringify(out));
  const ko = out.filter(x => x === null).length;
  console.log(`${out.length} textes, ${ko} échec(s)`);
})();
