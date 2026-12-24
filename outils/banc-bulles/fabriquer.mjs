// Fabrique les images SYNTHÉTIQUES du banc des bulles : de fausses fenêtres Dofus dessinées (décor, bulle bleu nuit
// ou gris sombre, bandeau parchemin du nom, liste de réponses, chat), avec de vraies répliques de PNJ.
// Ce ne sont pas des captures du jeu : elles vérifient que le repérage tient ses propres hypothèses (position,
// longueur, taille d'interface, fond clair ou sombre), pas qu'il marche sur le vrai jeu. Les vraies captures vont
// dans captures/ et joueurs/ (voir LISEZ-MOI.md).
//
// Usage (depuis la racine du dépôt) : node outils/banc-bulles/fabriquer.mjs
// Sortie : tts-server/cache/banc-bulles/synthetiques/ (images + attendu.json), refaite à l'identique à chaque fois.
// Répliques : celles des PNJ gardées par tts-server/dofusdb.py (tts-server/cache/dofusdb/), dont le nom est dans
// prototype-ocr/pnj.tsv et n'appartient qu'à un PNJ (DofusDB rend alors la réplique quand la page la cherche).
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { RACINE, DONNEES, lancerChrome, onglet, portLibre } from "./chrome.mjs";

const SORTIE = path.join(DONNEES, "synthetiques");
const CACHE_DB = path.join(RACINE, "tts-server", "cache", "dofusdb");
const JOUEUR = "Elfyne";   // pseudo du joueur dessiné à la place de « #1 »

// ---------- Répliques (PNJ, texte) ----------
const normName = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z]/g, "")
  .replace(/rn/g, "m").replace(/cl/g, "d").replace(/vv/g, "w");   // comme la page
const tsv = new Map();
for (const l of fs.readFileSync(path.join(RACINE, "prototype-ocr", "pnj.tsv"), "utf8").split("\n")) {
  const nom = l.split("\t")[0]; if (nom && !tsv.has(normName(nom))) tsv.set(normName(nom), nom);
}
const messages = new Map(), pnj = new Map();
for (const f of fs.readdirSync(CACHE_DB)) {
  const d = JSON.parse(fs.readFileSync(path.join(CACHE_DB, f), "utf8"));
  const lignes = Array.isArray(d) ? d : d.data || [];
  if (f.startsWith("_npc_messages")) for (const m of lignes) { if (m.message?.fr) messages.set(m.id, m.message.fr); }
  else if (f.startsWith("_npcs")) for (const n of lignes) {
    const nom = n.name?.fr; if (!nom) continue;
    const e = pnj.get(nom) || { ids: new Set(), msg: new Set() };
    e.ids.add(n.id); for (const m of n.dialogMessages || []) if (m && Number.isFinite(m[0])) e.msg.add(m[0]);   // [id du message, id du texte]
    pnj.set(nom, e);
  }
}
const paires = [];
for (const [nom, e] of pnj) {
  if (e.ids.size !== 1 || e.msg.size > 50 || tsv.get(normName(nom)) !== nom) continue;
  for (const id of e.msg) {
    const t = messages.get(id);
    if (t && !/[$<>{}]|#[02-9]/.test(t) && t.length >= 15 && t.length <= 340) paires.push({ pnj: nom, texte: t.trim() });
  }
}
// Tirage stable (graine fixe) : mêmes images à chaque fabrication.
let graine = 20261224;
const hasard = () => ((graine = (graine * 1103515245 + 12345) % 2147483648) / 2147483648);
paires.sort((a, b) => (a.pnj + a.texte).localeCompare(b.pnj + b.texte));
for (let i = paires.length - 1; i > 0; i--) { const j = Math.floor(hasard() * (i + 1)); [paires[i], paires[j]] = [paires[j], paires[i]]; }
console.log(`${paires.length} répliques utilisables (${new Set(paires.map(p => p.pnj)).size} PNJ).`);

// ---------- Variantes ----------
// W×H : taille de la fenêtre ; s : taille de l'interface ; fond : clair (prairie) ou sombre (grotte) ;
// bulle : bleu nuit ou gris ; pos : centre, gauche ou droite-bas ; lignes : 1 à 4 ; police ; rep : liste de réponses.
const V = [
  { f: "s01-1080-centre-1ligne", W: 1920, H: 1080, s: 1, lignes: 1 },
  { f: "s02-1080-centre-2lignes", W: 1920, H: 1080, s: 1, lignes: 2 },
  { f: "s03-1080-centre-3lignes", W: 1920, H: 1080, s: 1, lignes: 3 },
  { f: "s04-1080-centre-4lignes", W: 1920, H: 1080, s: 1, lignes: 4 },
  { f: "s05-1080-fond-sombre", W: 1920, H: 1080, s: 1, lignes: 2, fond: "sombre" },
  { f: "s06-1080-fond-sombre-gris", W: 1920, H: 1080, s: 1, lignes: 3, fond: "sombre", bulle: "gris" },
  { f: "s07-1080-gris-1ligne", W: 1920, H: 1080, s: 1, lignes: 1, bulle: "gris" },
  { f: "s08-1080-petite-interface", W: 1920, H: 1080, s: 0.85, lignes: 2 },
  { f: "s09-1080-grande-interface", W: 1920, H: 1080, s: 1.2, lignes: 3 },
  { f: "s10-1080-gauche", W: 1920, H: 1080, s: 1, lignes: 2, pos: "gauche" },
  { f: "s11-1080-droite-bas", W: 1920, H: 1080, s: 1, lignes: 2, pos: "droite" },
  { f: "s12-1440-centre", W: 2560, H: 1440, s: 1.33, lignes: 2 },
  { f: "s13-1440-fond-sombre-4lignes", W: 2560, H: 1440, s: 1.33, lignes: 4, fond: "sombre" },
  { f: "s14-1440-petite-interface", W: 2560, H: 1440, s: 1, lignes: 3 },
  { f: "s15-1440-grande-interface-gris", W: 2560, H: 1440, s: 1.6, lignes: 1, bulle: "gris" },
  { f: "s16-720-petite-fenetre", W: 1280, H: 720, s: 0.67, lignes: 2 },
  { f: "s17-1080-pseudo-joueur", W: 1920, H: 1080, s: 1, lignes: 3, joueur: true },
  { f: "s18-1080-didascalie", W: 1920, H: 1080, s: 1, lignes: 0, didascalie: true },
  { f: "s19-1080-reduite-jpeg", W: 1920, H: 1080, s: 1, lignes: 3, jpeg: true },
  { f: "s20-1440-georgia-sans-reponses", W: 2560, H: 1440, s: 1.33, lignes: 2, bulle: "gris", police: "Georgia", rep: false },
  { f: "n01-1080-infobulle-objet", W: 1920, H: 1080, s: 1, negatif: "infobulle" },
  { f: "n02-1080-sans-bulle", W: 1920, H: 1080, s: 1, negatif: "vide" },
];
const polices = ["Verdana", "Arial", "Tahoma", "Segoe UI"];
V.forEach((v, i) => { v.police ||= polices[i % polices.length]; v.fond ||= "clair"; v.bulle ||= "nuit"; v.pos ||= "centre"; if (v.rep === undefined) v.rep = true; v.graine = 1000 + i; });

// ---------- Dessin (dans Chrome : vraies polices, vrai rendu du texte) ----------
const DESSIN = String.raw`
window.dessiner = function (v, candidats, joueur) {
  let g0 = v.graine; const rnd = () => ((g0 = (g0 * 1103515245 + 12345) % 2147483648) / 2147483648);
  const { W, H, s } = v, c = document.createElement("canvas"); c.width = W; c.height = H;
  const g = c.getContext("2d");
  // Décor : tuiles et taches (prairie claire ou grotte sombre), quelques objets.
  for (let y = 0; y < H; y += 40) for (let x = 0; x < W; x += 40) {
    const h = v.fond === "clair" ? 85 + rnd() * 30 : 200 + rnd() * 30, l = v.fond === "clair" ? 38 + rnd() * 14 : 7 + rnd() * 12;
    g.fillStyle = "hsl(" + h + "," + (v.fond === "clair" ? 35 : 25) + "%," + l + "%)"; g.fillRect(x, y, 40, 40);
  }
  for (let i = 0; i < 70; i++) {
    const h = v.fond === "clair" ? [30, 45, 110, 200][i % 4] : [210, 190, 30, 260][i % 4];
    g.fillStyle = "hsl(" + h + "," + (20 + rnd() * 40) + "%," + (v.fond === "clair" ? 25 + rnd() * 45 : 5 + rnd() * 25) + "%)";
    g.beginPath(); g.ellipse(rnd() * W, rnd() * H * 0.85, 20 + rnd() * 120 * s, 15 + rnd() * 70 * s, rnd() * 3, 0, 7); g.fill();
  }
  // Chat en bas à gauche et barre de sorts en bas au centre (interface sombre, hors zone de la bulle).
  g.fillStyle = "rgba(12,14,22,0.88)"; g.fillRect(W * 0.01, H * 0.8, W * 0.3, H * 0.18);
  g.fillStyle = "#d8d8d8"; g.font = Math.round(13 * s) + "px Verdana";
  ["[Général] Quelqu'un pour le donjon ?", "[Commerce] Vends parchemins de sagesse", "(Groupe) on y va dans 5 min"].forEach((t, i) => g.fillText(t, W * 0.015, H * 0.83 + i * 22 * s));
  for (let i = 0; i < 12; i++) { g.fillStyle = "rgb(" + (40 + i * 9) + ",50,40)"; g.fillRect(W * 0.38 + i * 50 * s, H * 0.92, 44 * s, 44 * s); }
  const res = { W, H };
  if (v.negatif === "vide") return { url: c.toDataURL("image/png"), res };
  const nuit = [20, 26, 52], gris = [30, 30, 34], fond = v.bulle === "nuit" ? nuit : gris, rgb = a => "rgb(" + a.join(",") + ")";
  const bw = Math.round(620 * s), pad = Math.round(30 * s), haut = Math.round(50 * s), lh = Math.round(27 * s), bas = Math.round(22 * s);
  const fpx = Math.round(18 * s);
  if (v.negatif === "infobulle") {   // infobulle d'objet : panneau sombre sans bandeau de nom (doit être ignorée)
    const x = Math.round(W * 0.42), y = Math.round(H * 0.3), w = Math.round(380 * s), h = Math.round(200 * s);
    g.fillStyle = rgb(fond); g.fillRect(x, y, w, h); g.strokeStyle = "rgb(110,120,160)"; g.lineWidth = Math.max(1, s * 1.5); g.strokeRect(x, y, w, h);
    g.fillStyle = "#f0d070"; g.font = "bold " + fpx + "px " + v.police; g.fillText("Bottes du Bouftou", x + pad, y + 40 * s);
    g.fillStyle = "#e8e8ee"; g.font = fpx + "px " + v.police;
    ["Niveau 12", "POIDS : 5 pods", "PRIX MOYEN : 340 kamas", "+20 Vitalité"].forEach((t, i) => g.fillText(t, x + pad, y + (78 + i * 28) * s));
    return { url: c.toDataURL("image/png"), res: { ...res, boite: { x, y, w, h } } };
  }
  // Réplique : première candidate dont le texte tient en v.lignes lignes (texte ajusté comme dans le jeu).
  g.font = fpx + "px " + v.police;
  const couper = t => {
    const out = [];
    for (const para of t.split("\n")) {
      let l = "";
      for (const m of para.split(/ +/)) { const e = l ? l + " " + m : m; if (g.measureText(e).width > bw - 2 * pad && l) { out.push(l); l = m; } else l = e; }
      out.push(l);
    }
    return out;
  };
  let choix = null;
  for (const k of candidats) {
    if (!!v.joueur !== /#1/.test(k.texte)) continue;
    if (!!v.didascalie !== /\*[^*]+\*/.test(k.texte)) continue;
    const texte = k.texte.replace(/#1/g, joueur), l = couper(texte);
    if ((v.lignes && l.length === v.lignes) || (!v.lignes && l.length <= 4)) { choix = { ...k, dessine: texte, lignes: l }; break; }
  }
  if (!choix) return { erreur: "aucune réplique de " + v.lignes + " lignes" };
  const n = choix.lignes.length, bh = haut + n * lh + bas;
  const x = Math.round(v.pos === "gauche" ? W * 0.06 : v.pos === "droite" ? W * 0.58 : (W - bw) / 2);
  const y = Math.round(v.pos === "droite" ? H * 0.42 : H * 0.16);
  // Liste de réponses du joueur sous la bulle : panneau sombre aux rangées plus claires.
  if (v.rep) {
    const ry = y + bh + Math.round(14 * s), rh = Math.round(34 * s), nr = 2 + (v.graine % 2);
    g.fillStyle = rgb(fond); g.fillRect(x, ry, bw, nr * rh + 8 * s);
    ["Qui êtes-vous ?", "Je dois y aller.", "Parlez-moi de cet endroit."].slice(0, nr).forEach((t, i) => {
      g.fillStyle = "rgb(42,54,96)"; g.fillRect(x + 4 * s, ry + 4 * s + i * rh, bw - 8 * s, rh - 4 * s);
      g.fillStyle = "#f2f2f2"; g.font = Math.round(16 * s) + "px " + v.police; g.fillText((i + 1) + ". " + t, x + 16 * s, ry + i * rh + 25 * s);
    });
  }
  // Bulle : fond plein, liseré clair, pointe vers le PNJ, boutons ⋮ et × en haut à droite.
  g.fillStyle = rgb(fond); g.fillRect(x, y, bw, bh);
  g.beginPath(); g.moveTo(x + 40 * s, y + bh); g.lineTo(x + 56 * s, y + bh + 9 * s); g.lineTo(x + 72 * s, y + bh); g.fill();   // pointe plus courte que l'écart avec les réponses
  g.strokeStyle = "rgb(110,120,160)"; g.lineWidth = Math.max(1, s * 1.5); g.strokeRect(x + 0.5, y + 0.5, bw - 1, bh - 1);
  g.fillStyle = "#c8c8d0"; g.font = Math.round(20 * s) + "px Arial"; g.fillText("⋮", x + bw - 56 * s, y + 30 * s); g.fillText("×", x + bw - 30 * s, y + 30 * s);
  g.fillStyle = "#ececf2"; g.font = fpx + "px " + v.police;
  choix.lignes.forEach((l, i) => g.fillText(l, x + pad, y + haut + i * lh + Math.round(19 * s)));
  // Bandeau parchemin du nom, à cheval sur le haut de la bulle ; nom en blanc cerné de brun, écrit surtout au-dessus du
  // bord de la bulle (géométrie supposée par locateNameBanner : parchemin plein sur ~30 px sous le bord à 1080p).
  g.font = "bold " + Math.round(19 * s) + "px " + v.police;
  const nw = g.measureText(choix.pnj).width, pw = Math.max(Math.round(160 * s), Math.round(nw + 44 * s));
  const px = Math.round(x + bw * 0.12), py = Math.round(y - 30 * s), ph = Math.round(60 * s);
  const gr = g.createLinearGradient(0, py, 0, py + ph); gr.addColorStop(0, "rgb(216,186,130)"); gr.addColorStop(1, "rgb(190,155,100)");
  g.fillStyle = gr; g.fillRect(px, py, pw, ph);
  g.strokeStyle = "rgb(120,85,50)"; g.lineWidth = Math.max(1, 2 * s); g.strokeRect(px + 1, py + 1, pw - 2, ph - 2);
  g.lineWidth = Math.max(2, 3 * s); g.strokeStyle = "rgb(60,40,20)"; g.lineJoin = "round";
  const tx = px + (pw - nw) / 2, ty = y + Math.round(1 * s);
  g.strokeText(choix.pnj, tx, ty); g.fillStyle = "rgb(246,241,230)"; g.fillText(choix.pnj, tx, ty);
  let url = c.toDataURL("image/png"), boite = { x, y, w: bw, h: bh };
  if (v.jpeg) {   // comme l'image jointe à un signalement : réduite à 1280 px de large, JPEG
    const k = 1280 / W, r = document.createElement("canvas"); r.width = 1280; r.height = Math.round(H * k);
    r.getContext("2d").drawImage(c, 0, 0, r.width, r.height); url = r.toDataURL("image/jpeg", 0.7);
    boite = { x: Math.round(x * k), y: Math.round(y * k), w: Math.round(bw * k), h: Math.round(bh * k) };
    res.W = r.width; res.H = r.height;
  }
  return { url, res: { ...res, boite }, pnj: choix.pnj, texte: choix.dessine, lignes: n };
};`;

const port = await portLibre();
const profil = path.join(os.tmpdir(), "banc-bulles-fabriquer-" + process.pid);
const chrome = await lancerChrome(port, profil);
console.log(`Chrome PID ${chrome.pid}`);
try {
  const p = await onglet(port);
  await p.evaluer(DESSIN);
  fs.mkdirSync(SORTIE, { recursive: true });
  for (const f of fs.readdirSync(SORTIE)) if (/^[sn]\d\d-.*\.(png|jpg)$/.test(f)) fs.rmSync(path.join(SORTIE, f));
  const attendu = {}, pris = new Set();
  for (const v of V) {
    const candidats = paires.filter(k => !pris.has(k.texte)).slice(0, 400);
    const r = await p.evaluer(`dessiner(${JSON.stringify(v)}, ${JSON.stringify(candidats)}, ${JSON.stringify(JOUEUR)})`);
    if (r.erreur) { console.log(`${v.f} : ${r.erreur}`); continue; }
    const ext = v.jpeg ? ".jpg" : ".png", nom = v.f + ext;
    fs.writeFileSync(path.join(SORTIE, nom), Buffer.from(r.url.split(",")[1], "base64"));
    if (r.texte) pris.add(candidats.find(k => k.pnj === r.pnj && k.texte.replace(/#1/g, JOUEUR) === r.texte)?.texte);
    attendu[nom] = v.negatif
      ? { texte: "", pnj: "", bulle: false, synthetique: true, note: v.negatif === "vide" ? "aucune bulle" : "infobulle d'objet sans nom : à ignorer", boite: r.res.boite || null }
      : { texte: r.texte, pnj: r.pnj, synthetique: true, lignes: r.lignes, boite: r.res.boite,
          note: `${r.res.W}×${r.res.H}, interface ×${v.s}, fond ${v.fond}, bulle ${v.bulle}, ${v.pos}, ${v.police}${v.rep ? "" : ", sans réponses"}${v.jpeg ? ", réduite en JPEG" : ""}` };
    console.log(`${nom} : ${v.negatif ? "(négatif)" : `${r.pnj}, ${r.lignes} ligne(s)`}`);
  }
  fs.writeFileSync(path.join(SORTIE, "attendu.json"), JSON.stringify(attendu, null, 2) + "\n");
  fs.writeFileSync(path.join(SORTIE, "LISEZ-MOI.txt"), "Images SYNTHÉTIQUES (fausses fenêtres Dofus dessinées par outils/banc-bulles/fabriquer.mjs), pas des captures du jeu.\n");
  console.log(`${Object.keys(attendu).length} images dans ${SORTIE}`);
  await p.fermer();
} finally {
  await chrome.arreter();
}
