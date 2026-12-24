// Essais de trier.mjs avec des retours inventés : node outils/retours/test-trier.mjs
// Rien n'est lu sur GitHub (la commande gh est remplacée) ; tout s'écrit dans un dossier temporaire, effacé à la fin.
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { principal, decouper, lireOptions } from "./trier.mjs";

const ici = path.dirname(fileURLToPath(import.meta.url)), racine = path.resolve(ici, "..", "..");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "tri-retours-"));
const depot = path.join(tmp, "depot"), cache = path.join(tmp, "cache");
fs.mkdirSync(path.join(depot, "images"), { recursive: true });
const ecrire = (f, ...blocs) => fs.writeFileSync(path.join(depot, f), blocs.join("\n"));
const bloc = (...l) => l.join("\n") + "\n";

const rep = (date, mot, bulle, com = "—") => bloc(`Date : ${date} UTC`, "Type : prononciation", "PNJ : Garde Essai",
  `Bulle : « ${bulle} »`, `Lu : « ${bulle} »`, `Mot : ${mot}`, `Commentaire : ${com}`);
ecrire("repliques-2026-11.txt", rep("2026-11-02 10:00", "Astrub", "Bienvenue à Astrub : la « vieille » ville."));
ecrire("repliques-2026-12.txt",
  rep("2026-12-01 09:00", "astrub.", "Retourne à Astrub dans 3 jours.", "![x](https://exemple.invalid/a.png) <b>"),
  rep("2026-12-02 09:00", "—", "Une phrase sans mot signalé."),
  "n'importe quoi\nsur deux lignes\n",
  bloc("Date : 2026-12-03 09:00 UTC", "Type : prononciation", "PNJ : —"));
fs.writeFileSync(path.join(depot, "images", "a.jpg"), Buffer.from([0xFF, 0xD8, 0xFF, 0xE0, 1, 2]));
fs.writeFileSync(path.join(depot, "images", "faux.jpg"), "pas une image");
const bul = (date, image, com = "—") => bloc(`Date : ${date} UTC`, "Type : bulle non repérée", "PNJ : Otomaï", "Position : [4,-18]", `Commentaire : ${com}`, `Image : ${image}`);
ecrire("bulles-2026-12.txt", bul("2026-12-04 10:00", "images/a.jpg", "la bulle en haut"), bul("2026-12-05 10:00", "—"),
  bul("2026-12-06 10:00", "images/../../x.jpg"), bul("2026-12-07 10:00", "images/faux.jpg"), bul("2026-12-08 10:00", "images/absente.jpg"));
const msg = (date, t) => bloc(`Date : ${date} UTC`, "Type : message", "Page : voix", "Navigateur : —", "État : prête : voix chargée", `Message : « ${t} »`);
// Fins de ligne Windows et BOM : un fichier repris à la main reste lisible.
fs.writeFileSync(path.join(depot, "messages-2026-12.txt"), "\uFEFF" + [msg("2026-12-01 08:00", "Ancien"), msg("2026-12-09 08:00", "Récent : merci")].join("\n").replace(/\n/g, "\r\n"));
ecrire("LISEZ.md", "à ignorer");

let essais = 0;
const essai = (nom, f) => { f(); essais++; console.log("ok -", nom); };
const muet = { dire: () => {}, maintenant: new Date(2026, 11, 24, 12) };
const args = ["--dossier", depot, "--cache", cache];
const lire = f => fs.readFileSync(f, "utf8");
const joueurs = path.join(cache, "banc-bulles", "joueurs");

try {
  essai("découpage : champs, « », valeurs vides, blocs illisibles", () => {
    const r = decouper(lire(path.join(depot, "repliques-2026-12.txt")), "repliques");
    assert.equal(r.blocs.length, 2);
    assert.equal(r.mauvais.length, 2);
    assert.equal(r.blocs[1].champs.Mot, "");
    assert.equal(r.blocs[0].champs.Bulle, "Retourne à Astrub dans 3 jours.");
    assert.equal(decouper(lire(path.join(depot, "repliques-2026-11.txt")), "repliques").blocs[0].champs.Bulle, "Bienvenue à Astrub : la « vieille » ville.");
    assert.equal(decouper(lire(path.join(depot, "messages-2026-12.txt")), "messages").blocs[1].champs.Message, "Récent : merci");
  });

  const premier = principal(args, muet);
  const texte = lire(premier.rapport);

  essai("premier tri : comptes et nom du rapport", () => {
    assert.deepEqual(premier.nb, { repliques: 3, bulles: 5, messages: 2, illisibles: 2 });
    assert.equal(path.basename(premier.rapport), "tri-2026-12-24.md");
  });
  essai("prononciation : groupée par mot, dictionnaire signalé, texte envoyé aujourd'hui", () => {
    assert.match(texte, /### astrub : 2 signalement\(s\)/i);
    assert.match(texte, /Déjà au dictionnaire\*\* : « Astrub »/);
    assert.match(texte, /Envoyé aujourd'hui : « Retourne à Astrube dans trois jours\. » \(différent\)/);
    assert.match(texte, /### Mot non précisé : 1 signalement/);
    assert.match(texte, /- Proposition : \n/);
    assert.ok(!texte.includes("**Attention** : forSpeech"));
  });
  essai("textes de joueurs neutralisés dans le Markdown", () => {
    assert.ok(!texte.includes("![x]") && !texte.includes("<b>") && !texte.includes("https://exemple"));
  });
  essai("bulles : image rangée, attendu.json, chemins et faux JPEG refusés", () => {
    assert.ok(fs.existsSync(path.join(joueurs, "a.jpg")));
    assert.deepEqual(JSON.parse(lire(path.join(joueurs, "attendu.json"))), { "a.jpg": { texte: "", pnj: "Otomaï" } });
    assert.deepEqual(fs.readdirSync(joueurs).sort(), ["a.jpg", "attendu.json"]);
    assert.match(texte, /chemin d'image refusé/);
    assert.match(texte, /ce n'est pas un JPEG/);
    assert.match(texte, /téléchargement raté/);
  });
  essai("messages : le plus récent en tête", () => assert.ok(texte.indexOf("Récent : merci") < texte.indexOf("> Ancien")));

  essai("second tri : seulement l'image ratée, sans écraser le premier rapport ni attendu.json", () => {
    fs.writeFileSync(path.join(joueurs, "attendu.json"), JSON.stringify({ "a.jpg": { texte: "complété", pnj: "Otomaï" } }));
    fs.writeFileSync(path.join(depot, "images", "absente.jpg"), Buffer.from([0xFF, 0xD8, 0xFF, 0xE0]));
    const r = principal(args, muet);
    assert.deepEqual(r.nb, { repliques: 0, bulles: 1, messages: 0, illisibles: 0 });
    assert.equal(path.basename(r.rapport), "tri-2026-12-24-2.md");
    const a = JSON.parse(lire(path.join(joueurs, "attendu.json")));
    assert.equal(a["a.jpg"].texte, "complété");
    assert.ok(a["absente.jpg"]);
    assert.equal(principal(args, muet).rapport, "");
  });
  essai("nouveau retour ajouté à la fin : lui seul est trié, total rappelé", () => {
    fs.appendFileSync(path.join(depot, "repliques-2026-12.txt"), "\n" + rep("2026-12-20 09:00", "Astrub", "Astrub !"));
    const r = principal([...args, "--sans-phonemes"], muet);
    assert.equal(r.nb.repliques, 1);
    assert.match(lire(r.rapport), /1 signalement\(s\) \(3 en tout\)/);
  });
  essai("--tout : tout revient", () => assert.equal(principal([...args, "--tout", "--sans-phonemes"], muet).nb.repliques, 4));

  essai("GitHub : lecture seule (GET), image comprise", () => {
    const appels = [];
    const gh = a => {
      appels.push(a);
      const chemin = decodeURIComponent(/contents\/?([^?]*)\?ref=main$/.exec(a.at(-1))[1]);
      if (!chemin) return Buffer.from(JSON.stringify(fs.readdirSync(depot, { withFileTypes: true }).map(e => ({ name: e.name, type: e.isFile() ? "file" : "dir" }))));
      return fs.readFileSync(path.join(depot, chemin));
    };
    const r = principal(["--cache", path.join(tmp, "cache-gh"), "--sans-phonemes"], { ...muet, gh });
    assert.equal(r.nb.messages, 2);
    assert.ok(fs.existsSync(path.join(tmp, "cache-gh", "banc-bulles", "joueurs", "a.jpg")));
    for (const a of appels) {
      assert.deepEqual(a.slice(0, 3), ["api", "--method", "GET"]);
      assert.ok(!a.some(x => ["-f", "-F", "--field", "--raw-field", "--input"].includes(x)));
    }
  });
  essai("GitHub : dépôt absent = message clair, rien d'écrit ; dépôt vide = rien à trier", () => {
    const echec = m => () => { throw Object.assign(new Error("Command failed"), { stderr: m }); };
    const c = path.join(tmp, "cache-vide");
    assert.throws(() => principal(["--cache", c], { ...muet, gh: echec("gh: Not Found (HTTP 404)") }), /dépôt pas encore créé/);
    assert.equal(principal(["--cache", c], { ...muet, gh: echec("gh: This repository is empty. (HTTP 404)") }).rapport, "");
    assert.ok(!fs.existsSync(c));
  });
  essai("--cache dans un dossier suivi par git : refusé", () => {
    assert.throws(() => lireOptions(["--cache", path.join(racine, "outils")]), /tts-server\/cache/);
    assert.throws(() => lireOptions(["--inconnue"]), /Option inconnue/);
    assert.ok(lireOptions([]).cache.endsWith(path.join("tts-server", "cache")));
  });
  console.log(`\n${essais} essais réussis.`);
  if (process.env.GARDER) console.log(premier.rapport);
} finally {
  if (!process.env.GARDER) fs.rmSync(tmp, { recursive: true, force: true });
}
