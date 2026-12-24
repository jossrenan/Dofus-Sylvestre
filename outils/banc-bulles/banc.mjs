// Banc des bulles : passe chaque image du banc dans la page des voix, telle qu'elle est (rien n'est modifié dans
// son code), et mesure le repérage de la bulle, le nom lu, le texte lu et le texte final qui serait dit.
//
// Usage (depuis la racine du dépôt) :
//   node outils/banc-bulles/banc.mjs [--site <dossier>] [--dossiers synthetiques,captures,joueurs] [--sans-dofusdb] [--nom <étiquette>]
//   --site : dossier servi (par défaut prototype-ocr/ ; ou le site construit par construire.py, comme en ligne)
//   --sans-dofusdb : la page ne joint pas DofusDB (texte de l'OCR seulement, comme hors connexion)
// Sortie : tts-server/cache/banc-bulles/resultats/resultats-AAAA-MM-JJ[-étiquette].json et .md
//
// Comment : la page est ouverte sur http://127.0.0.2:<port>/?outils dans un Chrome sans fenêtre. Chaque image est
// chargée par le champ « Charger une capture » des outils de test (comme le ferait le propriétaire), puis montrée à
// la surveillance comme si c'était la fenêtre Dofus partagée (un flux vidéo fait de l'image : aucun vrai partage
// d'écran). La page fait alors son travail habituel : repérage (findDialogue), bandeau du nom (locateNameBanner,
// readNpcName), lecture (tesseract.js), nettoyage (cleanText), recherche du texte exact chez DofusDB (lookupNpc).
// Le banc ne fait qu'écouter ces fonctions ; seule la voix est coupée (le texte qui serait dit est noté).
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { RACINE, DONNEES, lancerChrome, onglet, servir, portLibre, attendre } from "./chrome.mjs";

const args = process.argv.slice(2), opt = n => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : null; };
const SITE = path.resolve(opt("--site") || path.join(RACINE, "prototype-ocr"));
const SANS_DB = args.includes("--sans-dofusdb");
const ETIQUETTE = opt("--nom");
const dossiers = (opt("--dossiers") || fs.readdirSync(DONNEES).filter(d => fs.existsSync(path.join(DONNEES, d, "attendu.json"))).join(","))
  .split(",").filter(Boolean);
const SORTIE = path.join(DONNEES, "resultats");

// ---------- Mesures ----------
function lev(a, b) {
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    prev = cur;
  }
  return prev[b.length];
}
const espaces = s => String(s || "").replace(/\s+/g, " ").trim();
const pourCer = s => espaces(s).replace(/[’‘]/g, "'").replace(/[“”]/g, '"');
const normNom = s => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z]/g, "");
function iou(a, b) {
  if (!a || !b) return 0;
  const x1 = Math.max(a.x, b.x), y1 = Math.max(a.y, b.y), x2 = Math.min(a.x + a.w, b.x + b.w), y2 = Math.min(a.y + a.h, b.y + b.h);
  const i = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  return i / (a.w * a.h + b.w * b.h - i);
}

// ---------- Écoute de la page (aucune ligne de son code n'est changée) ----------
const ECOUTE = String.raw`(() => {
  if (window.__banc) return "déjà";
  const B = window.__banc = { cur: {}, charges: 0 };
  const o = B.orig = { findDialogue, cleanText, readNpcName, lookupNpc, setImage };
  findDialogue = function (f) {
    const r = o.findDialogue(f);
    if (f === video) { B.cur.regards = (B.cur.regards || 0) + 1; if (r && !B.cur.vu) { B.cur.vu = performance.now(); B.cur.boite = r; } }
    return r;
  };
  cleanText = function (raw) { const r = o.cleanText(raw); if (B.cur.t0) { B.cur.brut = raw; B.cur.lu = r; B.cur.tTexte = performance.now(); } return r; };
  readNpcName = async function (...a) { const r = await o.readNpcName(...a); B.cur.nomLu = r; return r; };
  lookupNpc = async function (nom, texte) {
    const t = performance.now(), r = await o.lookupNpc(nom, texte);
    B.cur.recherche = { pnj: r && r.pnj ? r.pnj.nom : null, texteJeu: !!(r && r.message), ms: Math.round(performance.now() - t) };
    return r;
  };
  setImage = function (img) { o.setImage(img); B.charges++; };
  // La voix est coupée : on note seulement le texte qui serait dit.
  speakDialogue = function (text, force, speaker) { B.cur.voix = performance.now(); B.cur.final = text; B.cur.pnjFinal = speaker; return true; };
  // « Fenêtre Dofus » : un flux vidéo fait de l'image du banc (aucun partage d'écran).
  const c = B.ecran = document.createElement("canvas"); c.width = 1920; c.height = 1080;
  B.gris = () => { const g = c.getContext("2d"); g.fillStyle = "rgb(128,128,128)"; g.fillRect(0, 0, c.width, c.height); };
  B.gris(); B.src = null;
  setInterval(() => { if (B.src) c.getContext("2d").drawImage(B.src, 0, 0); }, 50);
  navigator.mediaDevices.getDisplayMedia = async () => c.captureStream(20);
  return "ok";
})()`;

// Prépare une image chargée (variable « image » de la page) : mesure directe du repérage, puis la montre à la surveillance.
const MONTRER = String.raw`(async () => {
  const B = __banc, img = image, W = img.naturalWidth, H = img.naturalHeight;
  const t = document.createElement("canvas"); t.width = W; t.height = H; t.getContext("2d").drawImage(img, 0, 0);
  const pix = t.getContext("2d").getImageData(0, 0, W, H).data;
  const t1 = performance.now(), boite = B.orig.findDialogue(t), msRep = performance.now() - t1;
  const bandeau = boite ? locateNameBanner(pix, W, H, boite) : null;
  B.src = null;
  if (B.ecran.width !== W || B.ecran.height !== H || !timer) {
    if (timer) stopWatch();
    B.ecran.width = W; B.ecran.height = H; B.gris();
    await startWatch();
    await new Promise(r => setTimeout(r, 3000));   // préchauffe de la lecture (warmOcr), sans bulle à l'écran
  } else { B.gris(); await new Promise(r => setTimeout(r, 1300)); }   // bulle fermée : la page oublie la précédente
  forgetRead();
  B.cur = { t0: performance.now() };
  B.src = img;
  return { W, H, directe: boite, bandeau, msRep: +msRep.toFixed(1) };
})()`;

const ETAT = `(() => { const c = __banc.cur, s = document.querySelector("#status").textContent; return { ...c, etat: s, maintenant: performance.now() }; })()`;

// ---------- Déroulé ----------
const images = [];
for (const d of dossiers) {
  const fa = path.join(DONNEES, d, "attendu.json");
  if (!fs.existsSync(fa)) { console.log(`(${d} : pas d'attendu.json, ignoré)`); continue; }
  const attendu = JSON.parse(fs.readFileSync(fa, "utf8"));
  for (const [f, a] of Object.entries(attendu)) {
    const chemin = path.join(DONNEES, d, f);
    if (!fs.existsSync(chemin)) { console.log(`${d}/${f} : image absente, ignorée`); continue; }
    images.push({ id: `${d}/${f}`, chemin, a });
  }
}
if (!images.length) { console.log("Aucune image : lance d'abord « node outils/banc-bulles/fabriquer.mjs » ou ajoute des captures."); process.exit(1); }
if (!fs.existsSync(path.join(SITE, "index.html"))) { console.log(`Pas de index.html dans ${SITE}`); process.exit(1); }

const serveur = await servir(SITE);
const port = await portLibre();
const profil = path.join(os.tmpdir(), "banc-bulles-" + process.pid);
const chrome = await lancerChrome(port, profil);
console.log(`Site ${SITE} sur ${serveur.url} ; Chrome PID ${chrome.pid} ; ${images.length} images.`);
const lignes = [];
try {
  const p = await onglet(port);
  if (SANS_DB) { await p.envoyer("Network.enable"); await p.envoyer("Network.setBlockedURLs", { urls: ["*api.dofusdb.fr*"] }); }
  // Deux chargements : au premier, le service worker du site construit s'installe (et la page se rechargerait).
  await p.aller(serveur.url + "?outils", 5000);
  await p.aller(serveur.url + "?outils", 4000);
  if (await p.evaluer("typeof findDialogue") !== "function") throw new Error("la page n'a pas chargé (findDialogue absent)");
  await p.evaluer(ECOUTE);
  for (const im of images) {
    const avant = await p.evaluer("__banc.charges");
    await p.choisirFichier("#file", im.chemin);
    for (let i = 0; i < 100 && await p.evaluer("__banc.charges") === avant; i++) await attendre(50);
    const m = await p.evaluer(MONTRER);
    let e, fin = "délai dépassé";
    for (const debut = Date.now(); Date.now() - debut < 25000; await attendre(100)) {
      e = await p.evaluer(ETAT);
      const ecoule = e.maintenant - e.t0;
      if (e.voix) { fin = "lue"; break; }
      if (e.lu === "" && e.maintenant - e.tTexte > 300) { fin = "rien de lisible"; break; }
      if (e.lu && !e.voix && e.maintenant - e.tTexte > 5000) { fin = "lue mais pas dite"; break; }
      if (/ignorée/.test(e.etat) && e.vu) { fin = "sans bandeau de nom : ignorée"; break; }
      if (!e.vu && ecoule > 2500) { fin = "aucune bulle repérée"; break; }
    }
    await p.evaluer("__banc.src = null, __banc.gris(), 0");
    const a = { ...im.a, pnj: /^[\s—-]*$/.test(im.a.pnj || "") ? "" : im.a.pnj }, positive = a.bulle !== false;   // « — » : PNJ non indiqué (signalement)
    const r = {
      image: im.id, synthetique: !!a.synthetique, attendu: { bulle: positive, pnj: a.pnj || "", texte: a.texte || "" },
      taille: `${m.W}×${m.H}`, fin,
      trouvee: !!e.vu, boite: e.boite || null, boiteDirecte: m.directe, bandeau: !!m.bandeau,
      iou: a.boite && m.directe ? +iou(m.directe, a.boite).toFixed(2) : null,
      nomLu: e.nomLu ?? null, pnj: e.pnjFinal || e.recherche?.pnj || null, texteJeu: !!e.recherche?.texteJeu,
      brut: e.brut ?? null, lu: e.lu ?? null, final: e.final ?? null,
      ms: { reperage: m.msRep, vu: e.vu ? Math.round(e.vu - e.t0) : null, texte: e.tTexte && e.vu ? Math.round(e.tTexte - e.vu) : null,
            voix: e.voix && e.vu ? Math.round(e.voix - e.vu) : null, recherche: e.recherche?.ms ?? null },
      etat: e.etat
    };
    if (positive && a.texte) {
      const t = pourCer(a.texte);
      r.cer = r.lu ? +(lev(pourCer(r.lu), t) / t.length).toFixed(3) : 1;
      r.exact = !!r.final && espaces(r.final) === espaces(a.texte);
    }
    if (positive && a.pnj) r.pnjJuste = !!r.pnj && normNom(r.pnj) === normNom(a.pnj);
    if (!positive) r.fausseLecture = !!r.final;
    lignes.push(r);
    console.log(`${im.id} : ${fin}` + (r.cer !== undefined ? `, erreur ${(r.cer * 100).toFixed(1)} %, ${r.exact ? "texte exact" : "texte différent"}` : "")
      + (r.pnj ? `, ${r.pnj}` : "") + (r.ms.voix ? `, ${r.ms.voix} ms` : ""));
  }
  const err = p.journal.filter(l => !/favicon/.test(l));
  if (err.length) console.log("Erreurs de la page :\n  " + err.slice(0, 8).join("\n  "));
  await p.fermer();
} finally {
  await chrome.arreter();
  serveur.fermer();
}

// ---------- Bilan ----------
const pos = lignes.filter(r => r.attendu.bulle), neg = lignes.filter(r => !r.attendu.bulle);
const avecTexte = pos.filter(r => r.cer !== undefined), avecNom = pos.filter(r => r.pnjJuste !== undefined);
const moy = a => a.length ? a.reduce((s, x) => s + x, 0) / a.length : null;
const med = a => { if (!a.length) return null; const b = [...a].sort((x, y) => x - y); return b[Math.floor(b.length / 2)]; };
const lues = avecTexte.filter(r => r.lu);
const bilan = {
  images: lignes.length, bulles: pos.length, sansBulle: neg.length,
  trouvees: pos.filter(r => r.trouvee).length,
  boitesJustes: pos.filter(r => r.iou !== null && r.iou >= 0.5).length, boitesConnues: pos.filter(r => r.iou !== null).length,
  bandeaux: pos.filter(r => r.bandeau).length,
  lues: pos.filter(r => r.lu).length,
  cerMoyen: moy(avecTexte.map(r => r.cer)), cerMoyenLues: moy(lues.map(r => r.cer)),
  exacts: avecTexte.filter(r => r.exact).length, avecTexte: avecTexte.length,
  pnjJustes: avecNom.filter(r => r.pnjJuste).length, avecNom: avecNom.length,
  texteJeu: pos.filter(r => r.texteJeu).length,
  faussesLectures: neg.filter(r => r.fausseLecture).length,
  msVoixMediane: med(pos.map(r => r.ms.voix).filter(x => x !== null)),
  msTexteMediane: med(pos.map(r => r.ms.texte).filter(x => x !== null)),
  msReperageMoyen: moy(lignes.map(r => r.ms.reperage))
};
const jour = new Date().toISOString().slice(0, 10), base = `resultats-${jour}${ETIQUETTE ? "-" + ETIQUETTE.replace(/[^\w-]/g, "_") : ""}`;
fs.mkdirSync(SORTIE, { recursive: true });
const sortie = { date: new Date().toISOString(), site: SITE.startsWith(RACINE) ? path.relative(RACINE, SITE).replace(/\\/g, "/") || "." : SITE.replace(/\\/g, "/"), dofusdb: !SANS_DB, dossiers, bilan, lignes };
fs.writeFileSync(path.join(SORTIE, base + ".json"), JSON.stringify(sortie, null, 1) + "\n");

const pc = (n, d) => d ? `${n}/${d} (${Math.round(100 * n / d)} %)` : "—";
const f1 = x => x === null || x === undefined ? "—" : (x * 100).toFixed(1).replace(".", ",") + " %";
const cel = s => String(s ?? "").replace(/\|/g, "\\|").replace(/\n/g, " ");
const md = [
  `# Banc des bulles : ${jour}${ETIQUETTE ? ` (${ETIQUETTE})` : ""}`, "",
  `Site : \`${sortie.site}\` · DofusDB : ${SANS_DB ? "coupé" : "joint"} · dossiers : ${dossiers.join(", ")}` +
    (lignes.some(r => r.synthetique) ? ` · **${lignes.filter(r => r.synthetique).length} images synthétiques** (fausses fenêtres dessinées, pas le vrai jeu)` : ""), "",
  "| Mesure | Résultat |", "|---|---|",
  `| Bulles repérées | ${pc(bilan.trouvees, bilan.bulles)} |`,
  `| Cadre juste (recouvrement ≥ 50 %) | ${pc(bilan.boitesJustes, bilan.boitesConnues)} |`,
  `| Bandeau du nom repéré | ${pc(bilan.bandeaux, bilan.bulles)} |`,
  `| Bulles lues (texte non vide) | ${pc(bilan.lues, bilan.bulles)} |`,
  `| Erreur caractères moyenne (bulle non lue = 100 %) | ${f1(bilan.cerMoyen)} |`,
  `| Erreur caractères moyenne des bulles lues | ${f1(bilan.cerMoyenLues)} |`,
  `| PNJ reconnu | ${pc(bilan.pnjJustes, bilan.avecNom)} |`,
  `| Texte exact du jeu trouvé (DofusDB) | ${pc(bilan.texteJeu, bilan.bulles)} |`,
  `| Texte final exact (celui qui serait dit) | ${pc(bilan.exacts, bilan.avecTexte)} |`,
  `| Fausses lectures (images sans bulle de PNJ) | ${neg.length ? `${bilan.faussesLectures}/${neg.length}` : "—"} |`,
  `| Bulle vue → texte lu (médiane) | ${bilan.msTexteMediane ?? "—"} ms |`,
  `| Bulle vue → voix (médiane) | ${bilan.msVoixMediane ?? "—"} ms |`,
  `| Repérage sur l'image entière (moyenne) | ${bilan.msReperageMoyen?.toFixed(1) ?? "—"} ms |`, "",
  "| Image | Fin | Cadre | Nom lu | PNJ | Erreur | Exact | Bulle→voix |", "|---|---|---|---|---|---|---|---|",
  ...lignes.map(r => `| ${cel(r.image)} | ${cel(r.fin)} | ${r.iou ?? (r.trouvee ? "oui" : "non")} | ${cel(r.nomLu ?? "—")} | ${r.pnjJuste === undefined ? "—" : r.pnjJuste ? "oui" : "**non**"} | ${r.cer === undefined ? "—" : f1(r.cer)} | ${r.exact === undefined ? (r.attendu.bulle ? "—" : r.fausseLecture ? "**lue à tort**" : "ignorée") : r.exact ? "oui" : "**non**"} | ${r.ms.voix ?? "—"} |`),
  "", "## Textes différents", "",
  ...lignes.filter(r => r.exact === false).flatMap(r => [`- **${cel(r.image)}**`, `  - attendu : ${cel(r.attendu.texte)}`, `  - lu : ${cel(r.lu ?? "—")}`, `  - dit : ${cel(r.final ?? "—")}`]),
  ""
];
fs.writeFileSync(path.join(SORTIE, base + ".md"), md.join("\n"));
console.log(`\n${md.slice(4, 19).join("\n")}\n\nRésultats : ${path.join(SORTIE, base)}.md et .json`);
