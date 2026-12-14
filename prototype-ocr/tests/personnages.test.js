// Tests du registre des personnages : rattachement des noms mal lus et choix des voix.
// Lancer : node prototype-ocr/tests/personnages.test.js
const fs = require("fs");
const path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const pick = n => html.match(new RegExp(`function ${n}\\([\\s\\S]*?\\n}\\n`))[0];
const pickConst = n => html.match(new RegExp(`const ${n} = [\\s\\S]*?;\\n`))[0];

// Faux environnement de page : localStorage, sélecteurs et voix du serveur.
const env = `
  const store = {}; const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => store[k] = String(v) };
  const els = { perNpc: { checked: true }, accents: { checked: false }, pocketNarr: { value: "browser" }, narrVoice: { value: "" }, engine: { value: "pocket" } };
  const $ = id => els[id];
  let npcs = {}, loreSexes = { "Rathrosk": { sexe: "M" } };
  let pocketVoices = ["estelle", "piper-jessica", "piper-siwis", "piper-pierre", "piper-gilles", "piper-mls-1", "javert", "piper-floue"];  // estelle sans fiche : jamais choisie
  const voiceInfo = {
    "piper-jessica": { sexe: "F", sexe_sur: true, langue: "français" },
    "piper-siwis": { sexe: "F", sexe_sur: true, langue: "français" },
    "piper-pierre": { sexe: "M", sexe_sur: true, langue: "français" },
    "piper-gilles": { sexe: "M", sexe_sur: true, langue: "français", registre: "grave" },
    "piper-mls-1": { sexe: "M", sexe_sur: true, langue: "français", registre: "moyen" },
    "javert": { sexe: "M", sexe_sur: true, langue: "anglais" },
    "piper-floue": { sexe: "F", sexe_sur: true, langue: "français", clarte: 0.6 },
  };
  const frenchVoices = () => [];
  function saveNpcs() {} function renderNpcs() {}
`;
const api = new Function(env + [pickConst("normName"), pick("lev"), pick("canonName"), pick("meetNpc"),
  pick("hashName"), pick("voicePool"), pick("npcVoice"), pick("browserSex"), pick("wantedRegister"),
  pick("applyGameProfile")].join("\n") +
  "\nconst BROWSER_SEX = { F: /Denise/i, M: /Henri/i };" +
  "\nreturn { meetNpc, npcVoice, applyGameProfile, npcs: () => npcs, info: () => voiceInfo };")();

let ok = 0, total = 0;
function check(label, cond, got) {
  total++; if (cond) ok++;
  console.log(`${cond ? "OK   " : "ÉCHEC"}  ${label}${cond ? "" : " -> " + JSON.stringify(got)}`);
}

const a = api.meetNpc("Draconiros");
check("nouveau personnage", a === "Draconiros", a);
const b = api.meetNpc("Draconiras");
check("nom abîmé par l'OCR rattaché (Draconiras -> Draconiros)", b === "Draconiros", b);
api.meetNpc("Tiarna");                       // première lecture abîmée (rn au lieu de m)
api.meetNpc("Tiama"); const c = api.meetNpc("Tiama");
check("vote : l'orthographe la plus lue remplace une première lecture abîmée", c === "Tiama" && !api.npcs()["Tiarna"], Object.keys(api.npcs()));
check("nom différent = autre personnage", c !== "Draconiros", c);
const anon1 = api.npcVoice(null, "local"), anon2 = api.npcVoice(null, "local");
check("PNJ non reconnu -> voix au hasard, gardée pendant la conversation", anon1 !== "" && anon1 === anon2, [anon1, anon2]);
check("voix peu claire (mots avalés) jamais attribuée",
  ![..."abcdefghijklmnopqrstuvwxyz"].some(c => { const n = api.meetNpc("Femme" + c); api.npcs()[n].sexe = "F"; return api.npcVoice(n, "local") === "piper-floue"; }));
for (const c of "abcdefghijklmnopqrstuvwxyz") delete api.npcs()["Femme" + c];
const vInconnu = api.npcVoice("Draconiros", "local");
check("sexe inconnu -> une voix propre au PNJ, pas la voix par défaut", vInconnu !== "" && api.npcVoice("Draconiros", "local") === vInconnu, vInconnu);
delete api.npcs()["Draconiros"].voix; api.npcs()["Draconiros"].voix = "";   // la suite des tests repart de zéro
const r = api.meetNpc("Rathrosk");
check("sexe tiré du lore (Rathrosk : M)", api.npcs()[r].sexe === "M", api.npcs()[r]);
const vr = api.npcVoice("Rathrosk", "local");
check("voix d'homme, française", ["piper-pierre", "piper-gilles", "piper-mls-1"].includes(vr), vr);
check("voix stable d'une phrase à l'autre", api.npcVoice("Rathrosk", "local") === vr, api.npcVoice("Rathrosk", "local"));
api.npcs()["Sigrid"] = { sexe: "M", voix: "", voixNav: "", vu: 0 };
const vs = api.npcVoice("Sigrid", "local");
check("deux PNJ masculins -> deux voix différentes", vs !== vr && ["piper-pierre", "piper-gilles", "piper-mls-1"].includes(vs), vs);
api.npcs()["Tiama"].sexe = "F";
const vt = api.npcVoice("Tiama", "local");
check("voix de femme pour un PNJ féminin", ["piper-jessica", "piper-siwis"].includes(vt), vt);

// Données du jeu
api.meetNpc("Draconiros");
api.applyGameProfile("Draconiros", { sexe: "M", sexe_detail: "homme (probable)", sexe_sur: false, nature: "créature", taille: 300 });
check("sexe tiré des données du jeu", api.npcs()["Draconiros"].sexe === "M" && api.npcs()["Draconiros"].sexe_source === "jeu", api.npcs()["Draconiros"]);
const vd = api.npcVoice("Draconiros", "local");
check("grand personnage (300 %) -> voix grave", vd === "piper-gilles", vd);
api.applyGameProfile("Rathrosk", { sexe: "F", sexe_detail: "femme", sexe_sur: true, nature: "humanoïde", taille: 100 });
check("le lore l'emporte sur les données du jeu", api.npcs()["Rathrosk"].sexe === "M", api.npcs()["Rathrosk"]);
api.npcs()["Tiama"].sexe_source = "toi"; api.npcs()["Tiama"].sexe = "M";
api.applyGameProfile("Tiama", { sexe: "F", sexe_detail: "femme", sexe_sur: true, nature: "créature", taille: 100 });
check("ton choix l'emporte sur les données du jeu", api.npcs()["Tiama"].sexe === "M", api.npcs()["Tiama"]);

// Notes de l'atelier d'écoute
api.info()["piper-jessica"].qualite = 2;          // mal notée : plus attribuée
api.info()["piper-siwis"].qualite = 5;
api.npcs()["Una"] = { sexe: "F", voix: "", voixNav: "", vu: 0 };
const vu = api.npcVoice("Una", "local");
check("voix notée 1 ou 2 jamais attribuée, la mieux notée d'abord", vu === "piper-siwis", vu);
api.info()["piper-siwis"].exclue = true;
api.npcs()["Pépita"] = { sexe: "F", voix: "", voixNav: "", vu: 0 };
const vp = api.npcVoice("Pépita", "local");
check("voix exclue jamais attribuée", vp !== "piper-siwis" && vp !== "piper-jessica", vp);
api.info()["piper-pierre"].age = "âgé";
api.npcs()["Vieux Sage"] = { sexe: "M", age: "âgé", voix: "", voixNav: "", vu: 0 };
const va = api.npcVoice("Vieux Sage", "local");
check("PNJ âgé -> voix notée âgée", va === "piper-pierre", va);

// Notes automatiques (modèles) et âge d'après le nom
const I = api.info();
I["piper-mls-1"].qualite_auto = 1.4; I["piper-gilles"].qualite_auto = 3.0; I["piper-pierre"].qualite_auto = 2.1;
delete I["piper-pierre"].age;
api.npcs()["Garde"] = { sexe: "M", voix: "", voixNav: "", vu: 0 };
const vg = api.npcVoice("Garde", "local");
check("note du modèle sous 2 : voix écartée", vg !== "piper-mls-1", vg);
api.npcs()["Garde2"] = { sexe: "M", voix: "", voixNav: "", vu: 0 };
for (const k of ["Rathrosk", "Sigrid", "Vieux Sage", "Garde", "Draconiros"]) delete api.npcs()[k];   // libère leurs voix
const vg2 = api.npcVoice("Garde2", "local");
check("note du modèle ≥ 2,5 préférée", vg2 === "piper-gilles", vg2);
api.meetNpc("Vieux Marin");
api.applyGameProfile("Vieux Marin", { sexe: "M", sexe_detail: "homme", sexe_sur: true, nature: "humanoïde", taille: 100, age: "âgé" });
check("âge tiré du nom (« Vieux … »)", api.npcs()["Vieux Marin"].age === "âgé" && api.npcs()["Vieux Marin"].age_source === "nom", api.npcs()["Vieux Marin"]);
api.npcs()["Vieux Marin"].age = "adulte"; api.npcs()["Vieux Marin"].age_source = "toi";
api.applyGameProfile("Vieux Marin", { sexe: "M", sexe_detail: "homme", sexe_sur: true, nature: "humanoïde", taille: 100, age: "âgé" });
check("ton âge l'emporte sur celui du nom", api.npcs()["Vieux Marin"].age === "adulte", api.npcs()["Vieux Marin"]);

console.log(`${ok}/${total} cas corrects`);
process.exit(ok === total ? 0 : 1);
