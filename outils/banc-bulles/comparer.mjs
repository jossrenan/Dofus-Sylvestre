// Compare deux passages du banc des bulles : ce qui s'améliore, ce qui se dégrade.
// Usage : node outils/banc-bulles/comparer.mjs <avant.json> <après.json>
// (fichiers de tts-server/cache/banc-bulles/resultats/ ; un nom seul y est cherché)
import fs from "node:fs";
import path from "node:path";
import { DONNEES } from "./chrome.mjs";

const lire = f => {
  const p = fs.existsSync(f) ? f : path.join(DONNEES, "resultats", f.endsWith(".json") ? f : f + ".json");
  return JSON.parse(fs.readFileSync(p, "utf8"));
};
if (process.argv.length < 4) { console.log("Usage : node outils/banc-bulles/comparer.mjs <avant.json> <après.json>"); process.exit(1); }
const A = lire(process.argv[2]), B = lire(process.argv[3]);
const pc = x => x === null || x === undefined ? "—" : (x * 100).toFixed(1).replace(".", ",") + " %";
const ecart = (a, b, sens = 1) => a === b ? "=" : (b - a) * sens > 0 ? "mieux" : "moins bien";

console.log(`Avant : ${A.date} (${A.site})\nAprès : ${B.date} (${B.site})\n`);
const ba = A.bilan, bb = B.bilan;
const L = [
  ["Bulles repérées", `${ba.trouvees}/${ba.bulles}`, `${bb.trouvees}/${bb.bulles}`, ecart(ba.trouvees / ba.bulles, bb.trouvees / bb.bulles)],
  ["Bandeau du nom repéré", `${ba.bandeaux}/${ba.bulles}`, `${bb.bandeaux}/${bb.bulles}`, ecart(ba.bandeaux / ba.bulles, bb.bandeaux / bb.bulles)],
  ["Erreur caractères moyenne", pc(ba.cerMoyen), pc(bb.cerMoyen), ecart(ba.cerMoyen, bb.cerMoyen, -1)],
  ["PNJ reconnu", `${ba.pnjJustes}/${ba.avecNom}`, `${bb.pnjJustes}/${bb.avecNom}`, ecart(ba.pnjJustes / (ba.avecNom || 1), bb.pnjJustes / (bb.avecNom || 1))],
  ["Texte final exact", `${ba.exacts}/${ba.avecTexte}`, `${bb.exacts}/${bb.avecTexte}`, ecart(ba.exacts / (ba.avecTexte || 1), bb.exacts / (bb.avecTexte || 1))],
  ["Fausses lectures", `${ba.faussesLectures}`, `${bb.faussesLectures}`, ecart(ba.faussesLectures, bb.faussesLectures, -1)],
  ["Bulle vue → voix (médiane)", `${ba.msVoixMediane ?? "—"} ms`, `${bb.msVoixMediane ?? "—"} ms`, ecart(ba.msVoixMediane, bb.msVoixMediane, -1)],
];
console.log("| Mesure | Avant | Après | |\n|---|---|---|---|");
for (const l of L) console.log(`| ${l.join(" | ")} |`);

const parImage = new Map(A.lignes.map(r => [r.image, r]));
const mieux = [], moins = [];
for (const b of B.lignes) {
  const a = parImage.get(b.image); if (!a) continue;
  if (a.trouvee !== b.trouvee) (b.trouvee ? mieux : moins).push(`${b.image} : bulle ${b.trouvee ? "repérée" : "plus repérée"}`);
  if (a.bandeau !== b.bandeau) (b.bandeau ? mieux : moins).push(`${b.image} : bandeau du nom ${b.bandeau ? "repéré" : "plus repéré"}`);
  if (a.pnjJuste !== undefined && a.pnjJuste !== b.pnjJuste) (b.pnjJuste ? mieux : moins).push(`${b.image} : PNJ ${b.pnjJuste ? "reconnu" : `plus reconnu (${b.pnj ?? "aucun"})`}`);
  if (a.exact !== undefined && a.exact !== b.exact) (b.exact ? mieux : moins).push(`${b.image} : texte final ${b.exact ? "exact" : "plus exact"}`);
  if (a.cer !== undefined && b.cer !== undefined && Math.abs(a.cer - b.cer) >= 0.01) (b.cer < a.cer ? mieux : moins).push(`${b.image} : erreur ${pc(a.cer)} → ${pc(b.cer)}`);
  if (a.fausseLecture !== undefined && a.fausseLecture !== b.fausseLecture) (b.fausseLecture ? moins : mieux).push(`${b.image} : ${b.fausseLecture ? "lue à tort" : "n'est plus lue à tort"}`);
}
console.log(`\nMieux (${mieux.length}) :${mieux.length ? "\n- " + mieux.join("\n- ") : " rien"}`);
console.log(`\nMoins bien (${moins.length}) :${moins.length ? "\n- " + moins.join("\n- ") : " rien"}`);
const absentes = B.lignes.filter(r => !parImage.has(r.image)).map(r => r.image);
if (absentes.length) console.log(`\nNouvelles images (pas dans « avant ») : ${absentes.join(", ")}`);
