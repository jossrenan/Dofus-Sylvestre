// Sons de la page pour l'entraînement v2 (docs/etude-voix-2026-12-25.md, piste 2).
// Pour chaque voix v2, chaque prise gardée (donnees/v2/<voix>/metadata.csv), les numéros de sons que la PAGE enverrait :
// texte tel quel (il est déjà passé par prononcer() : surtout ne pas le repasser), piper-phonemize en WebAssembly
// (prototype-ocr/lib/piper : l'outil de la page, pas l'espeak de Python), window.retoucherSons, puis la table
// phoneme_id_map du modèle : ^ _ son _ son _ … $ (webPhonemize dans prototype-ocr/index.html). La page envoie une
// phrase à la fois (toSentences -> splitSentences) : une ligne de plusieurs phrases est découpée de la même façon et
// donne ^ … $ ^ … $ (même découpe que les étiquettes v1 ; l'outil wasm, lui, colle les phrases sans espace : « ʁ.sa »).
//
//   node entrainement-voix/sons_page_v2.js                         toutes les voix de donnees/v2 (ou --voix a,b,c)
//   node entrainement-voix/sons_page_v2.js --reunir groupe-v2-sons-page --noms "fr-07=charles fr-06=estelle" javert fr-07 …
//        en plus : donnees/<nom>/metadata.csv au format phoneme_ids de piper1-gpl, voix dans l'ordre donné
//        (« v2/<voix>/wav/<f>.wav|<nom de la voix>|<texte>|<numéros séparés par des espaces> »)
//   --essai N : seulement les N premières prises de chaque voix (vérification)
//   --source propre : prises nettoyées de donnees/groupe-v2-propre/ (nettoyer_v2.py) au lieu de donnees/v2/
//   --anciennes memes-sons : parmi les lignes changées depuis la lecture (voix lue avec une version plus ancienne du
//        corpus : celle du 25/12 ou une de corpus_v2_versions/), garder celles dont
//        l'ancien et le nouveau texte donnent exactement les mêmes sons (« théâtre » / « téâtre ») ; par défaut toutes
//        sont écartées. Jamais toutes : 78 des 119 changements retirent un z de liaison (« morts‿et ») ou un son anglais
//        que l'outil met dans l'ancien texte et que Pocket n'a sans doute pas dit (étiquette fausse).
//
// Écrit dans donnees/sons-page-v2/ (jamais dans donnees/v2/, en lecture seule) :
//   <voix>.tsv           fichier wav, ligne du corpus, texte, sons, numéros (prises gardées)
//   <voix>.ecartees.tsv  fichier wav, motif, détail, texte
//   <voix>.empreinte     empreinte des entrées : la voix n'est pas recalculée si rien n'a changé
//   resume.json          lignes gardées / écartées par motif, nombre de chaque son, par voix et en tout
// Écartées : son anglais (ʌ ɪ θ ð ɹ ɒ iː ʲ, h hors « Heum »), autre son absent du français, son absent de la table,
// texte différent du corpus lu, ligne changée depuis la lecture (voix lue avec une version plus ancienne du corpus),
// wav absent.
"use strict";
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const ICI = __dirname, PROJET = path.dirname(ICI), R = path.join(PROJET, "prototype-ocr") + "/";
const V2 = path.join(ICI, "donnees", "v2");

const args = process.argv.slice(2), opt = {}, libres = [];
for (let i = 0; i < args.length; i++) {
  if (args[i].startsWith("--")) opt[args[i].slice(2)] = args[i + 1], i++;
  else libres.push(args[i]);
}
const SORTIE = path.resolve(opt.sortie || path.join(ICI, "donnees", "sons-page-v2"));
// --source propre : prises et wav de donnees/groupe-v2-propre/<voix>/ (nettoyer_v2.py : pauses, souffle, volume,
// rattrapage) ; l'empreinte du corpus lu reste celle de donnees/v2/<voix>/corpus_v2.sha1.
const PROPRE = opt.source === "propre", DOSSIER = PROPRE ? "groupe-v2-propre" : "v2", SRC = path.join(ICI, "donnees", DOSSIER);
const ESSAI = +(opt.essai || 0), ANCIENNES = opt.anciennes === "memes-sons";
const VOIX = (opt.voix ? opt.voix.split(",") : libres.length ? libres
  : fs.readdirSync(V2).filter(v => fs.existsSync(path.join(V2, v, "metadata.csv")))).filter(Boolean);
if (path.resolve(SORTIE).startsWith(path.resolve(V2))) throw new Error("donnees/v2 est en lecture seule");
fs.mkdirSync(SORTIE, { recursive: true });

// Chaîne de la page : mêmes fichiers que prototype-ocr/index.html.
const window = {};
new Function("window", fs.readFileSync(R + "voix/prononciation.js", "utf8"))(window);
const create = require(R + "lib/piper/piper_phonemize.js");
const CONFIG = JSON.parse(fs.readFileSync(R + "voix/fr_FR-sylvestre_groupe-medium.onnx.json", "utf8"));
const MAP = CONFIG.phoneme_id_map, VOIX_ESPEAK = CONFIG.espeak.voice;
const sha1 = b => crypto.createHash("sha1").update(b).digest("hex");
const ENTREES = sha1([R + "voix/prononciation.js", R + "lib/piper/piper_phonemize.wasm", R + "lib/piper/piper_phonemize.data",
  __filename].map(f => fs.readFileSync(f)).concat(Buffer.from(JSON.stringify(MAP))).reduce((a, b) => Buffer.concat([a, b])));

let phon = null, appels = 0;
const neuf = async () => {
  phon = await create({ print: d => { phon.out = d; }, printErr: () => {}, locateFile: u => R + "lib/piper/" + u.split("/").pop() });
  appels = 0;
};
// Le module garde de la mémoire à chaque appel et plante après ~60 à 120 (« Aborted », « null function ») : recréé
// toutes les 20 phrases et après une erreur, avec une seule reprise.
// Sons d'une phrase comme webPhonemize, SANS prononcer() (le texte du corpus y est déjà passé).
async function sonsPage(texte, reprise = false) {
  if (!phon || appels >= 20) await neuf();
  appels++; phon.out = null;
  try {
    phon.callMain(["-l", VOIX_ESPEAK, "--input", JSON.stringify([{ text: texte }]), "--espeak_data", "/espeak-ng-data"]);
    if (!phon.out) throw new Error("aucune sortie");
    const j = JSON.parse(phon.out);
    return window.retoucherSons([].concat(...j.phonemes));
  } catch (e) { phon = null; if (reprise) throw e; return sonsPage(texte, true); }
}
// splitSentences de prototype-ocr/index.html, recopiée telle quelle avec ses aides (sigles à points, coupe des phrases
// longues à la virgule) ; à recopier si la page change.
const LIAISON = "et|mais|ou|car|donc|puis|qui|que|qu'|dont|où|quand|lorsque|parce|pour|avec|sans|dans|sur|sous|depuis|avant|après|alors|comme|si|à|au|aux|vers|chez|contre";   // pas « de » : « les valeurs | de Bonta » couperait un nom
const POINT_SIGLE = "\u2024";   // point provisoire, remis avant la voix
function splitSentences(flat) {
  flat = flat.replace(/(?<![\p{L}\d])\p{Lu}\.(?:[ \t]?\p{Lu}\.)+/gu, (m, at, all) => {
    const apres = all.slice(at + m.length);
    const suite = /^[ \t]*[\p{Ll}\d,;:)(!?…]/u.test(apres) || (/ /.test(m) && /^ \p{Lu}\p{Ll}/u.test(apres));
    return m.slice(0, -1).replace(/\./g, POINT_SIGLE) + (suite ? POINT_SIGLE : ".");
  });
  const parts = flat.match(/[^.!?…]+[.!?…]+["»)]*|[^.!?…]+$/g) || [flat];
  const out = [];
  for (let p of parts.map(s => s.trim()).filter(Boolean)) {
    while (p.length > 220) { const cut = coupeLongue(p, 220); out.push(p.slice(0, cut).trim()); p = p.slice(cut).trim(); }
    if (p) out.push(p);
  }
  return out.map(s => s.split(POINT_SIGLE).join("."));
}

// Phrase de plus de 220 caractères : elle était coupée au dernier espace avant 220 (le Math.max entre la dernière virgule et le
// dernier espace prenait presque toujours l'espace : 330 coupes sur 335 dans les messages du jeu), au milieu d'un groupe
// (« l'un des plus vieux secrets de ma | confrérie. »). Ordre de préférence : la dernière virgule (ou ; : —) après 60
// caractères, sinon juste avant un mot de liaison (LIAISON, comme quickStart ; pas entre deux : « sans | que »), sinon le
// dernier espace.
function coupeLongue(p, max) {
  const fen = p.slice(0, max + 1), apres60 = i => i >= 60;
  const v = [...fen.matchAll(/[,;:—](?=\s)/g)].map(x => x.index + 1).filter(apres60);
  if (v.length) return v[v.length - 1];
  const l = [...fen.matchAll(new RegExp(`(?<!(?:^|\\s)(?:${LIAISON}))\\s(?=(?:${LIAISON})[\\s'’])`, "gu"))].map(x => x.index).filter(apres60);
  if (l.length) return l[l.length - 1];
  const e = fen.lastIndexOf(" ");
  return e > 0 ? e : max;
}
// Caractères que la page retire avant de lire (toSentences, stripMarks, forSpeech) : le texte appris ne doit pas en avoir.
const RETIRES = /[*~♪♫#_^|<>{}\[\]\\]/;
// Comme webPhonemize : retoucherSons, puis ^ _ (son _)* $ ; un son absent de la table est sauté par la page.
function numeros(sons) {
  const id = c => MAP[c] || [], ids = [...id("^"), ...id("_")], absents = [];
  for (const c of sons) { const x = MAP[c]; if (x) ids.push(...x, ...id("_")); else absents.push(c); }
  return { ids: ids.concat(id("$")), absents };
}

const ANGLAIS = /[ʌɪθðɹɒʲ]|iː/g;
// Sons du français que l'outil de la page envoie (accents, longueur, ponctuation, espace compris).
const FRANCAIS = new Set([..."aeiouyɛɔøœəɑpbtdkɡfvszʃʒmnɲŋlʁjwɥˈˌː ̃ ,.;:!?…—-()\"«»'’"]);

function lignes(f) { return fs.existsSync(f) ? fs.readFileSync(f, "utf8").split(/\r?\n/).filter(Boolean) : []; }
// Toutes les versions du corpus qu'une voix a pu lire : generer_v2.py garde une copie de chacune, nommée par son
// empreinte, dans corpus_v2_versions/ (le corpus peut changer pendant la génération : seules les voix suivantes lisent
// la nouvelle version).
const CORPUS = {};
const VERSIONS = path.join(ICI, "corpus_v2_versions");
for (const f of [path.join(ICI, "corpus_v2_avant-25-12.txt")].concat(fs.existsSync(VERSIONS)
  ? fs.readdirSync(VERSIONS).filter(x => /^[0-9a-f]{40}\.txt$/.test(x)).map(x => path.join(VERSIONS, x)) : []))
  if (fs.existsSync(f)) CORPUS[sha1(fs.readFileSync(f))] = { nom: path.relative(ICI, f).replace(/\\/g, "/"), l: lignes(f) };
CORPUS[sha1(fs.readFileSync(path.join(ICI, "corpus_v2.txt")))] = { nom: "corpus_v2.txt", l: lignes(path.join(ICI, "corpus_v2.txt")) };
const NOUVEAU = lignes(path.join(ICI, "corpus_v2.txt"));

async function traiterVoix(v) {
  const d = path.join(SRC, v), meta = path.join(d, "metadata.csv");
  if (!fs.existsSync(meta)) throw new Error(`${meta} absent${PROPRE ? " : lancer d'abord nettoyer_v2.py " + v : ""}`);
  const empF = path.join(V2, v, "corpus_v2.sha1"), emp = fs.existsSync(empF) ? fs.readFileSync(empF, "utf8").trim() : "";
  const corpus = CORPUS[emp];
  if (!corpus) throw new Error(`${v} : corpus_v2.sha1 (${emp || "absent"}) ne correspond à aucun corpus connu`);
  const brut = fs.readFileSync(meta);
  const empreinte = sha1(Buffer.concat([brut, Buffer.from(ENTREES + emp + ESSAI + ANCIENNES + DOSSIER)]));
  const fEmp = path.join(SORTIE, `${v}.empreinte`);
  if (fs.existsSync(fEmp) && fs.readFileSync(fEmp, "utf8").trim() === empreinte && fs.existsSync(path.join(SORTIE, `${v}.tsv`))) {
    console.log(`${v} : inchangée (${corpus.nom}), reprise de ${v}.tsv`);
    return JSON.parse(fs.readFileSync(path.join(SORTIE, `${v}.resume.json`), "utf8"));
  }
  let rows = brut.toString("utf8").split(/\r?\n/).filter(l => l.includes("|")).map(l => { const k = l.indexOf("|"); return [l.slice(0, k), l.slice(k + 1)]; });
  if (ESSAI) rows = rows.slice(0, ESSAI);
  const ancien = corpus.nom !== "corpus_v2.txt";
  const garde = [], ecart = [], motifs = {}, compte = {}; let anciennes = 0;
  const ecarte = (wav, motif, detail, t) => { ecart.push([wav, motif, detail, t].join("\t")); motifs[motif] = (motifs[motif] || 0) + 1; };
  const t0 = Date.now();
  for (const [k, [wav, texte]] of rows.entries()) {
    const n = +(/_(\d+)\.wav$/.exec(wav) || [])[1];
    if (!fs.existsSync(path.join(d, "wav", wav))) { ecarte(wav, "wav absent", "", texte); continue; }
    if (!n || corpus.l[n - 1] !== texte) { ecarte(wav, "texte différent du corpus lu", corpus.nom + " l." + n, texte); continue; }
    const changee = ancien && NOUVEAU[n - 1] !== texte;
    if (changee && !ANCIENNES) { ecarte(wav, "ligne changée depuis la lecture", NOUVEAU[n - 1], texte); continue; }
    if (changee) {
      const a = [], b = [];
      for (const s of splitSentences(texte)) a.push((await sonsPage(s)).join(""));
      for (const s of splitSentences(NOUVEAU[n - 1])) b.push((await sonsPage(s)).join(""));
      if (a.join("|") !== b.join("|")) { ecarte(wav, "ligne changée depuis la lecture", NOUVEAU[n - 1], texte); continue; }
    }
    if (RETIRES.test(texte)) { ecarte(wav, "caractère retiré par la page", (texte.match(RETIRES) || [""])[0], texte); continue; }
    const parPhrase = [];
    for (const s of splitSentences(texte)) parPhrase.push(await sonsPage(s));
    const sons = parPhrase.map(p => p.join("")).join(" | ");
    const angl = (sons.match(ANGLAIS) || []).concat(), nH = (sons.match(/h/g) || []).length;
    const nHeum = (texte.match(/(?<![\p{L}])heum(?![\p{L}])/giu) || []).length;
    if (nH > nHeum) angl.push("h");
    if (angl.length) { ecarte(wav, "son anglais", [...new Set(angl)].join(" ") + " : " + sons, texte); continue; }
    const autres = [...new Set([...sons.replace(/ \| /g, "")].filter(c => !FRANCAIS.has(c) && c !== "h"))];
    if (autres.length) { ecarte(wav, "son absent du français", autres.join(" ") + " : " + sons, texte); continue; }
    const r = parPhrase.map(numeros), absents = [...new Set([].concat(...r.map(x => x.absents)))];
    if (absents.length) { ecarte(wav, "son absent de la table", absents.join(" ") + " : " + sons, texte); continue; }
    for (const c of [].concat(...parPhrase)) compte[c] = (compte[c] || 0) + 1;
    if (changee) anciennes++;
    garde.push([wav, n, texte, sons, [].concat(...r.map(x => x.ids)).join(" ")].join("\t"));
    if ((k + 1) % 200 === 0) console.log(`  ${v} : ${k + 1}/${rows.length} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  fs.writeFileSync(path.join(SORTIE, `${v}.tsv`), garde.join("\n") + "\n");
  fs.writeFileSync(path.join(SORTIE, `${v}.ecartees.tsv`), ecart.join("\n") + (ecart.length ? "\n" : ""));
  const resume = { voix: v, corpus: corpus.nom, prises: rows.length, gardees: garde.length, ecartees: ecart.length, motifs, anciennes_gardees: anciennes, sons: compte };
  fs.writeFileSync(path.join(SORTIE, `${v}.resume.json`), JSON.stringify(resume, null, 1));
  fs.writeFileSync(fEmp, empreinte + "\n");
  console.log(`${v} (${corpus.nom}) : ${garde.length} gardées${anciennes ? ` (dont ${anciennes} lignes changées depuis la lecture)` : ""}, ${ecart.length} écartées ${JSON.stringify(motifs)} — ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  return resume;
}

(async () => {
  const resumes = [];
  for (const v of VOIX) resumes.push(await traiterVoix(v));
  const total = { prises: 0, gardees: 0, ecartees: 0, motifs: {}, sons: {} };
  for (const r of resumes) {
    total.prises += r.prises; total.gardees += r.gardees; total.ecartees += r.ecartees;
    for (const [m, n] of Object.entries(r.motifs)) total.motifs[m] = (total.motifs[m] || 0) + n;
    for (const [c, n] of Object.entries(r.sons)) total.sons[c] = (total.sons[c] || 0) + n;
  }
  const rares = Object.entries(total.sons).filter(([, n]) => n < 50).map(([c, n]) => `${c} ${n}`);
  fs.writeFileSync(path.join(SORTIE, "resume.json"), JSON.stringify({ voix: VOIX, total, rares, par_voix: resumes }, null, 1));
  console.log(`Total : ${total.gardees}/${total.prises} gardées ; sons sous 50 : ${rares.join(", ") || "aucun"}`);

  if (opt.reunir) {
    // Ordre des voix = numéros du modèle (piper1-gpl les donne dans l'ordre d'apparition) : ne jamais le changer.
    const NOMS = Object.fromEntries((opt.noms || "").split(/\s+/).filter(x => x.includes("=")).map(x => x.split("=")));
    const out = [];
    for (const v of VOIX)
      for (const l of lignes(path.join(SORTIE, `${v}.tsv`))) {
        const [wav, , texte, , ids] = l.split("\t");
        // csv.reader de piper : pas de « | » ni de guillemet dans le texte (il ne sert qu'au nom du cache)
        out.push(`${DOSSIER}/${v}/wav/${wav}|${NOMS[v] || v}|${texte.replace(/[|"]/g, " ")}|${ids}`);
      }
    const dir = path.join(ICI, "donnees", opt.reunir);
    if (path.resolve(dir).startsWith(path.resolve(V2))) throw new Error("donnees/v2 est en lecture seule");
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, "metadata.csv"), out.join("\n") + "\n");
    console.log(`${out.length} phrases, ${VOIX.length} voix -> ${path.join(dir, "metadata.csv")}`);
    for (const v of VOIX) console.log(`  ${v} -> ${NOMS[v] || v}`);
  }
})().catch(e => { console.error(e.stack || e); process.exit(1); });
