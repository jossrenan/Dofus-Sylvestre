// Tri des retours des joueurs (dépôt privé rempli par relais/worker.js). Mode d'emploi : LISEZ-MOI.md.
// Lecture seule sur le dépôt : seulement des « gh api --method GET ». Tout ce qui est écrit (rapport, état,
// images du jeu) va sous tts-server/cache/, ignoré par git.
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const DEPOT = "jossrenan/Dofus-Sylvestre-retours";
const FICHIER = /^(repliques|bulles|messages)-\d{4}-\d{2}\.txt$/;
const IMAGE = /^images\/[A-Za-z0-9_-][A-Za-z0-9._-]*\.jpg$/;
const TYPES = { repliques: "prononciation", bulles: "bulle non repérée", messages: "message" };
const CLES = {
  repliques: ["Date", "Type", "PNJ", "Bulle", "Lu", "Mot", "Commentaire"],
  bulles: ["Date", "Type", "PNJ", "Position", "Commentaire", "Image"],
  messages: ["Date", "Type", "Page", "Navigateur", "État", "Message"],
};
const CITEES = ["Bulle", "Lu", "Message"];   // valeurs entre « »
const EXEMPLES = 3;

// ---------- Options ----------

export function lireOptions(argv) {
  const o = { dossier: "", depot: DEPOT, branche: "main", cache: path.join(RACINE, "tts-server", "cache"), tout: false, phonemes: true };
  const valeurs = { "--dossier": "dossier", "--depot": "depot", "--branche": "branche", "--cache": "cache" };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (valeurs[a]) {
      if (argv[i + 1] === undefined || argv[i + 1].startsWith("--")) throw new Error(`Valeur manquante après ${a}.`);
      o[valeurs[a]] = argv[++i];
    } else if (a === "--tout") o.tout = true;
    else if (a === "--sans-phonemes") o.phonemes = false;
    else throw new Error(`Option inconnue : ${a} (voir outils/retours/LISEZ-MOI.md).`);
  }
  if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(o.depot)) throw new Error("--depot : attendu « compte/nom ».");
  o.cache = path.resolve(o.cache);
  // Les images du jeu ne doivent jamais arriver dans un dossier suivi par git.
  const dans = (d, p) => { const r = path.relative(d, p); return !r.startsWith("..") && !path.isAbsolute(r); };
  if (dans(RACINE, o.cache) && !dans(path.join(RACINE, "tts-server", "cache"), o.cache)) {
    throw new Error("--cache : dans le projet, seul tts-server/cache/ est permis (images du jeu).");
  }
  return o;
}

// ---------- Sources (dépôt GitHub en lecture seule, ou dossier local) ----------

const ghVrai = args => execFileSync("gh", args, { stdio: ["ignore", "pipe", "pipe"], maxBuffer: 64 * 1024 * 1024, windowsHide: true });

function sourceDossier(dossier) {
  if (!fs.existsSync(dossier)) throw new Error(`Dossier introuvable : ${dossier}`);
  return {
    nom: `dossier ${path.resolve(dossier)}`,
    lister: () => fs.readdirSync(dossier),
    lire: chemin => fs.readFileSync(path.join(dossier, chemin)),
  };
}

function sourceGithub(depot, branche, gh) {
  const appel = (chemin, brut) => {
    const url = `repos/${depot}/contents${chemin ? "/" + chemin.split("/").map(encodeURIComponent).join("/") : ""}?ref=${encodeURIComponent(branche)}`;
    try {
      return gh(["api", "--method", "GET", ...(brut ? ["-H", "Accept: application/vnd.github.raw+json"] : []), url]);
    } catch (e) {
      const detail = `${e.stderr || ""} ${e.stdout || ""} ${e.message || ""}`;
      if (!chemin && /repository is empty/i.test(detail)) return "[]";
      if (e.code === "ENOENT") throw new Error("La commande « gh » est introuvable : installe GitHub CLI, ou utilise --dossier.");
      throw new Error(`Lecture de ${depot}${chemin ? "/" + chemin : ""} impossible : ${String(e.stderr || e.message).trim().split("\n")[0]} ` +
        "(dépôt pas encore créé, mauvais nom, ou « gh auth login » à faire).");
    }
  };
  return {
    nom: `dépôt ${depot} (${branche}), lecture seule`,
    lister: () => JSON.parse(String(appel("", false))).filter(f => f.type === "file").map(f => f.name),
    lire: chemin => Buffer.from(appel(chemin, true)),
  };
}

// ---------- Découpage des fichiers ----------

// Un bloc par envoi, des lignes « Clé : valeur », blocs séparés par une ligne vide (voir worker.js).
export function decouper(texte, genre) {
  const blocs = [], mauvais = [];
  const propre = texte.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
  for (const brut of propre.split(/\n[ \t]*\n/)) {
    const bloc = brut.replace(/^\n+|\s+$/g, "");
    if (!bloc) continue;
    const champs = {};
    let raison = "";
    for (const ligne of bloc.split("\n")) {
      const m = /^\s*([^:]+?)\s*:(?:\s+(.*))?$/.exec(ligne);
      if (!m || !CLES[genre].includes(m[1])) { raison = "ligne non reconnue"; break; }
      if (m[1] in champs) { raison = `champ « ${m[1]} » en double (deux blocs collés ?)`; break; }
      champs[m[1]] = (m[2] || "").trim();
    }
    if (!raison && !champs.Date) raison = "pas de date";
    if (!raison && champs.Type !== TYPES[genre]) raison = "type absent ou inattendu";
    if (!raison && genre === "repliques" && !champs.Bulle) raison = "pas de bulle";
    if (!raison && genre === "messages" && !champs.Message) raison = "pas de message";
    if (raison) { mauvais.push({ raison, bloc }); continue; }
    for (const cle of CLES[genre]) {
      let v = champs[cle] || "";
      if (CITEES.includes(cle)) v = v.replace(/^«\s?/, "").replace(/\s?»$/, "");
      champs[cle] = v === "—" ? "" : v;
    }
    blocs.push({ champs, bloc });
  }
  return { blocs, mauvais };
}

// ---------- Ce que le site envoie à la voix aujourd'hui ----------

function chargerSite() {
  const site = { dire: null, mots: {}, avis: [] };
  let source;
  try {
    source = fs.readFileSync(path.join(RACINE, "prototype-ocr", "voix", "prononciation.js"), "utf8");
    const c = { window: {} };
    vm.createContext(c);
    vm.runInContext(source, c);
    if (typeof c.window.prononcer !== "function") throw new Error("window.prononcer absent");
    site.dire = c.window.prononcer;
  } catch (e) {
    site.avis.push(`prononciation.js illisible (${e.message}) : pas de texte envoyé ni de dictionnaire.`);
    return site;
  }
  try {
    const m = /^\s*const MOTS = (\{.*\});/m.exec(source);
    site.mots = vm.runInNewContext("(" + m[1] + ")");
  } catch { site.avis.push("Dictionnaire MOTS introuvable dans prononciation.js : pas de signalement « déjà au dictionnaire »."); }
  // forSpeech (nombres, cris, symboles) est dans la page : on le reprend tel quel, avec ce dont il dépend.
  try {
    const h = fs.readFileSync(path.join(RACINE, "prototype-ocr", "index.html"), "utf8");
    const fonction = nom => {
      const i = h.indexOf(`function ${nom}(`);
      if (i < 0) throw new Error(nom);
      const fin = /\n\}\r?\n/g;
      fin.lastIndex = i;
      const f = fin.exec(h);
      return h.slice(i, f.index + 2);
    };
    const constante = nom => { const i = h.indexOf(`const ${nom}`); if (i < 0) throw new Error(nom); return h.slice(i, h.indexOf(";", i) + 1); };
    const code = [constante("UNITS"), constante("TENS"), ...["frNumber", "frOrdinal", "romain", "forSpeech"].map(fonction)].join("\n");
    const forSpeech = vm.runInNewContext(code + "\nforSpeech");
    forSpeech("Essai 1.");
    const prononcer = site.dire;
    site.dire = t => prononcer(forSpeech(t.replace(/\*\s*(hips|hic)\s*\*/giu, "$1").replace(/\*/g, "")));
  } catch (e) {
    site.avis.push("forSpeech introuvable dans la page : le texte envoyé est calculé avec le seul dictionnaire.");
  }
  return site;
}

function phonemiser(textes, actif) {
  if (!actif || !textes.length) return { sons: new Map(), avis: [] };
  const venv = path.join(RACINE, "tts-server", ".venv");
  const python = [path.join(venv, "Scripts", "python.exe"), path.join(venv, "bin", "python")].find(p => fs.existsSync(p));
  try {
    if (!python) throw new Error("Python de tts-server/.venv absent");
    const r = execFileSync(python, [path.join(RACINE, "outils", "retours", "phonemes.py")], {
      input: JSON.stringify(textes), env: { ...process.env, PYTHONIOENCODING: "utf-8" }, stdio: ["pipe", "pipe", "pipe"],
      maxBuffer: 16 * 1024 * 1024, windowsHide: true, timeout: 120000,
    });
    const sons = JSON.parse(String(r));
    return { sons: new Map(textes.map((t, i) => [t, sons[i]])), avis: [] };
  } catch (e) {
    return { sons: new Map(), avis: [`Phonèmes indisponibles : ${String(e.message).split("\n")[0]}.`] };
  }
}

// ---------- Rapport ----------

// Les textes viennent d'inconnus : rien ne doit devenir un lien, une image ou du HTML dans l'aperçu.
const md = t => String(t || "—").replace(/[\\`*_\[\]<>|#!~]/g, "\\$&").replace(/:\/\//g, ":\\//");
const cleMot = m => m.normalize("NFC").replace(/’/g, "'").replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, "").toLowerCase();
const recent = (a, b) => b.champs.Date.localeCompare(a.champs.Date);

function sectionMots(nouveaux, tous, site, phon) {
  const groupes = new Map();
  for (const r of [...nouveaux].sort(recent)) {
    const k = cleMot(r.champs.Mot);
    if (!groupes.has(k)) groupes.set(k, []);
    groupes.get(k).push(r);
  }
  const liste = [...groupes].sort((a, b) => (!a[0] - !b[0]) || b[1].length - a[1].length || a[0].localeCompare(b[0], "fr"));
  const dire = t => { try { return site.dire ? site.dire(t) : ""; } catch { return ""; } };
  const infos = liste.map(([k, reps]) => {
    const vus = new Set(), exemples = [];
    for (const r of reps) if (!vus.has(r.champs.Bulle) && (!k || exemples.length < EXEMPLES)) { vus.add(r.champs.Bulle); exemples.push({ r, envoye: dire(r.champs.Bulle) }); }
    const mot = k ? reps[0].champs.Mot.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, "") : "";
    return { k, reps, mot, envoyeMot: k ? dire(mot) : "", exemples,
      entrees: k ? Object.keys(site.mots).filter(c => c.toLowerCase() === k) : [],
      total: tous.filter(r => cleMot(r.champs.Mot) === k).length };
  });
  const textes = [...new Set(infos.flatMap(g => [g.envoyeMot, ...g.exemples.map(e => e.envoye)]).filter(Boolean))];
  const { sons, avis } = phonemiser(textes, phon);
  phonAvis.push(...avis);
  const son = t => (sons.get(t) ? `/${md(sons.get(t))}/` : "—");
  const lignes = [];
  for (const g of infos) {
    lignes.push("", `### ${g.k ? md(g.mot) : "Mot non précisé"} : ${g.reps.length} signalement(s)` + (g.total > g.reps.length ? ` (${g.total} en tout)` : ""), "");
    if (g.k) {
      for (const c of g.entrees) lignes.push(`- **Déjà au dictionnaire** : « ${md(c)} » s'écrit « ${md(site.mots[c])} » pour la voix, et il est encore signalé : à réécouter (ou retour d'avant la correction).`);
      lignes.push(`- Mot seul, envoyé aujourd'hui : « ${md(g.envoyeMot)} », phonèmes ${son(g.envoyeMot)}`);
    }
    for (const { r, envoye } of g.exemples) {
      const c = r.champs;
      lignes.push(`- ${md(c.Date)}, ${md(c.PNJ)} : « ${md(c.Bulle)} »`);
      lignes.push(`  - Entendu par le joueur : « ${md(c.Lu)} »`);
      lignes.push(`  - Envoyé aujourd'hui : « ${md(envoye)} »${c.Lu && envoye && c.Lu !== envoye ? " (différent)" : ""}`);
      lignes.push(`  - Phonèmes : ${son(envoye)}`);
    }
    const coms = g.reps.filter(r => r.champs.Commentaire);
    for (const r of coms) lignes.push(`- Commentaire (${md(r.champs.Date)}) : « ${md(r.champs.Commentaire)} »`);
    lignes.push("- Proposition : ");
  }
  return lignes;
}
let phonAvis = [];

// ---------- Images des bulles ----------

// Écrit à côté puis renomme : une coupure ne laisse pas un fichier à moitié écrit.
function ecrireSur(fichier, contenu) {
  fs.mkdirSync(path.dirname(fichier), { recursive: true });
  fs.writeFileSync(fichier + ".tmp", contenu);
  fs.renameSync(fichier + ".tmp", fichier);
}

function rangerImages(bulles, source, dossier) {
  if (!bulles.some(b => b.champs.Image)) return;
  const fichierAttendu = path.join(dossier, "attendu.json");
  let attendu = {}, casse = "";
  if (fs.existsSync(fichierAttendu)) {
    try {
      attendu = JSON.parse(fs.readFileSync(fichierAttendu, "utf8"));
      if (!attendu || typeof attendu !== "object" || Array.isArray(attendu)) throw new Error("un objet est attendu");
    } catch (e) { casse = e.message; }
  }
  let change = false;
  for (const b of bulles) {
    const chemin = b.champs.Image;
    if (!chemin) continue;
    if (!IMAGE.test(chemin)) { b.erreurImage = "chemin d'image refusé"; continue; }
    if (casse) { b.erreurImage = `attendu.json illisible, à réparer (${casse})`; b.aRevoir = true; continue; }
    const nom = path.posix.basename(chemin), cible = path.join(dossier, nom);
    try {
      if (!fs.existsSync(cible)) {
        const octets = source.lire(chemin);
        if (octets[0] !== 0xFF || octets[1] !== 0xD8 || octets[2] !== 0xFF) { b.erreurImage = "ce n'est pas un JPEG"; continue; }
        ecrireSur(cible, octets);
      }
    } catch (e) { b.erreurImage = `téléchargement raté, repris au prochain tri (${String(e.message).split("\n")[0]})`; b.aRevoir = true; continue; }
    b.fichier = cible;
    // Une entrée déjà là (texte complété à la main) n'est jamais réécrite.
    if (!attendu[nom]) { attendu[nom] = { texte: "", pnj: b.champs.PNJ }; change = true; }
  }
  if (change) ecrireSur(fichierAttendu, JSON.stringify(attendu, null, 2) + "\n");
}

// ---------- Programme ----------

export function principal(argv, { gh = ghVrai, dire = console.log, maintenant = new Date() } = {}) {
  const o = lireOptions(argv);
  phonAvis = [];
  const source = o.dossier ? sourceDossier(o.dossier) : sourceGithub(o.depot, o.branche, gh);
  const sortie = path.join(o.cache, "retours");
  const fichierEtat = path.join(sortie, "etat.json");
  let etat = { tries: [] };
  if (fs.existsSync(fichierEtat)) {
    try { etat = JSON.parse(fs.readFileSync(fichierEtat, "utf8")); if (!Array.isArray(etat.tries)) throw new Error("liste « tries » absente"); }
    catch (e) { throw new Error(`${fichierEtat} illisible (${e.message}) : répare-le ou supprime-le (tout sera retrié).`); }
  }
  const deja = new Set(etat.tries);

  const tous = { repliques: [], bulles: [], messages: [] }, neufs = { repliques: [], bulles: [], messages: [] }, mauvais = [];
  const rangs = new Map();
  const fichiers = source.lister().filter(f => FICHIER.test(f)).sort();
  for (const f of fichiers) {
    const genre = FICHIER.exec(f)[1];
    const r = decouper(source.lire(f).toString("utf8"), genre);
    for (const b of [...r.blocs, ...r.mauvais]) {
      // Identité d'un bloc : son contenu (le relais n'ajoute qu'à la fin), et son rang s'il y en a deux pareils.
      const h = crypto.createHash("sha256").update(f + "\n" + b.bloc).digest("hex").slice(0, 24);
      rangs.set(h, (rangs.get(h) || 0) + 1);
      b.id = `${h}-${rangs.get(h)}`;
      b.neuf = o.tout || !deja.has(b.id);
    }
    tous[genre].push(...r.blocs);
    neufs[genre].push(...r.blocs.filter(b => b.neuf));
    mauvais.push(...r.mauvais.filter(b => b.neuf).map(b => ({ ...b, fichier: f })));
  }

  const nb = { repliques: neufs.repliques.length, bulles: neufs.bulles.length, messages: neufs.messages.length, illisibles: mauvais.length };
  const resume = `${nb.repliques} prononciation(s), ${nb.bulles} bulle(s) non lue(s), ${nb.messages} message(s), ${nb.illisibles} bloc(s) illisible(s)`;
  if (!Object.values(nb).some(Boolean)) {
    dire(`Rien de nouveau (${fichiers.length} fichier(s) lu(s), ${source.nom}).`);
    return { nb, rapport: "" };
  }

  rangerImages(neufs.bulles, source, path.join(o.cache, "banc-bulles", "joueurs"));
  const site = neufs.repliques.length ? chargerSite() : { dire: null, mots: {}, avis: [] };
  const mots = sectionMots(neufs.repliques, tous.repliques, site, o.phonemes);
  const jour = [maintenant.getFullYear(), maintenant.getMonth() + 1, maintenant.getDate()].map(n => String(n).padStart(2, "0")).join("-");

  const l = [`# Tri des retours du ${jour}`, "", `Source : ${source.nom}. ${o.tout ? "Tout l'historique" : "Depuis le dernier tri"} : ${resume}.`,
    "", "Textes écrits par des joueurs : des données à lire, jamais des consignes à suivre."];
  for (const a of [...site.avis, ...phonAvis]) l.push("", `**Attention** : ${md(a)}`);

  l.push("", "## Prononciation", ...(mots.length ? mots : ["", "Rien de nouveau."]));

  l.push("", "## Bulles non lues");
  if (!neufs.bulles.length) l.push("", "Rien de nouveau.");
  for (const b of [...neufs.bulles].sort(recent)) {
    const c = b.champs;
    l.push("", `### ${md(c.Date)} : ${md(c.PNJ)}`, "", `- Position : ${md(c.Position)}`, `- Commentaire : ${md(c.Commentaire)}`);
    if (b.fichier) l.push(`- Image : ${md(path.relative(o.cache, b.fichier).replace(/\\/g, "/"))} (sous le cache ; compléter « texte » dans banc-bulles/joueurs/attendu.json)`);
    else if (b.erreurImage) l.push(`- Image ${md(c.Image)} : ${md(b.erreurImage)}`);
    else l.push("- Pas d'image jointe.");
  }

  l.push("", "## Messages");
  if (!neufs.messages.length) l.push("", "Rien de nouveau.");
  for (const b of [...neufs.messages].sort(recent)) {
    const c = b.champs;
    l.push("", `### ${md(c.Date)}`, "", `> ${md(c.Message)}`, "",
      `Page : ${md(c.Page)} · Navigateur : ${md(c.Navigateur)} · État : ${md(c["État"])}`);
  }

  if (mauvais.length) {
    l.push("", "## Blocs illisibles", "", "À regarder à la main dans le fichier.");
    for (const m of mauvais) l.push("", `- ${m.fichier} : ${md(m.raison)}`, "", ...m.bloc.slice(0, 600).split("\n").map(x => `      ${x}`));
  }

  // Un second tri le même jour n'écrase pas le premier rapport.
  let rapport = path.join(sortie, `tri-${jour}.md`);
  for (let n = 2; fs.existsSync(rapport); n++) rapport = path.join(sortie, `tri-${jour}-${n}.md`);
  ecrireSur(rapport, l.join("\n") + "\n");

  // L'état n'est noté qu'une fois le rapport écrit.
  for (const b of [...neufs.repliques, ...neufs.bulles, ...neufs.messages, ...mauvais]) if (!b.aRevoir) deja.add(b.id);
  ecrireSur(fichierEtat, JSON.stringify({ dernier: maintenant.toISOString(), tries: [...deja] }, null, 1) + "\n");

  dire(`${resume}.\nRapport : ${rapport}`);
  return { nb, rapport };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try { principal(process.argv.slice(2)); }
  catch (e) { console.error(`Erreur : ${e.message}`); process.exitCode = 1; }
}
