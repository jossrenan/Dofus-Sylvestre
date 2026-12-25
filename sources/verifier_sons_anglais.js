// Mots lus en anglais par la page : chaque mot des textes passe par la même chaîne que la page des voix
// (prononcer, piper-phonemize wasm, retoucherSons) ; un son qui n'existe pas en français (ɪ ʊ ð θ ɹ ɐ æ ʌ ɜ ɒ)
// veut dire que l'outil a basculé sur ses règles anglaises. L'outil de la page est plus ancien que celui de
// l'entraînement : vérifier ici, pas avec Python. À lancer avant de publier un changement du dictionnaire.
//   node sources/verifier_sons_anglais.js fichier1 fichier2 …     (par défaut : textes du site, sources/site/*.json)
const fs = require("fs"), path = require("path");
const R = path.join(__dirname, "..", "prototype-ocr") + "/";
const window = {};
new Function("window", fs.readFileSync(R + "voix/prononciation.js", "utf8"))(window);
const create = require(R + "lib/piper/piper_phonemize.js");
const ANGLAIS = /[ɪʊðθɹɐæʌɜɒ]/;
const fichiers = process.argv.slice(2).length ? process.argv.slice(2)
  : fs.readdirSync(path.join(__dirname, "site")).filter(f => f.endsWith(".json")).map(f => path.join(__dirname, "site", f));
const texte = fichiers.map(f => fs.readFileSync(f, "utf8")).join("\n")
  .replace(/<[^>]+>/g, " ").replace(/"[a-z_]+"\s*:/g, " ");   // balises et clés JSON : jamais lues
const mots = [...new Set(texte.match(/[A-Za-zÀ-ÿœŒ]+(?:['’-][A-Za-zÀ-ÿœŒ]+)*/g) || [])].sort();

(async () => {
  let phon = null, appels = 0;
  const neuf = async () => { phon = await create({ print: d => { phon.out = d; }, printErr: () => {}, locateFile: u => R + "lib/piper/" + u.split("/").pop() }); appels = 0; };
  // Module recréé tous les 10 appels (gros lots) et après une erreur : il garde de la mémoire à chaque appel.
  const sons = async (t, reprise = false) => {
    if (!phon || appels >= 10) await neuf();
    appels++; phon.out = null;
    try { phon.callMain(["-l", "fr", "--input", JSON.stringify([{ text: window.prononcer(t) }]), "--espeak_data", "/espeak-ng-data"]); }
    catch (e) { phon = null; if (reprise) throw e; return sons(t, true); }
    return window.retoucherSons([].concat(...JSON.parse(phon.out).phonemes)).join("");
  };
  const trouves = [];
  for (let i = 0; i < mots.length; i += 60) {
    const lot = mots.slice(i, i + 60), parts = (await sons(lot.join(", ") + ".")).replace(/\.$/, "").split(", ");
    for (let k = 0; k < lot.length; k++) {
      const s = parts.length === lot.length ? parts[k] : await sons(lot[k] + ".");   // découpe ratée : mot par mot
      if (ANGLAIS.test(s)) trouves.push(`${lot[k]}  ->  ${s}`);
    }
  }
  console.log(`${mots.length} mots, ${trouves.length} lus en anglais` + (trouves.length ? " :\n  " + trouves.join("\n  ") : "."));
  process.exitCode = trouves.length ? 1 : 0;
})();
