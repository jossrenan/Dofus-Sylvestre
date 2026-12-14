// Test du texte prononçable (lettres étirées, nombres, rires…), sans navigateur.
// Lancer depuis le dossier du projet : node prototype-ocr/tests/parole.test.js
const fs = require("fs");
const path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const js = html.match(/<script>([\s\S]*)<\/script>/)[1];
const fn = name => js.match(new RegExp("\\nfunction " + name + "\\([\\s\\S]*?\\n}\\n"))[0];
const konst = name => js.match(new RegExp("\\nconst " + name + " = [\\s\\S]*?;\\n"))[0];
const { forSpeech, frNumber } = new Function(konst("UNITS") + konst("TENS") + fn("frNumber") + fn("frOrdinal") + fn("forSpeech") +
  "\nreturn { forSpeech, frNumber };")();

const cases = [
  // messages réels du jeu
  ["Deeeemandez mes parchemins et mes livres anciens !", "Demandez mes parchemins et mes livres anciens !"],
  ["Hmmm... Oui, cela fera l'affaire.", "Hmm… Oui, cela fera l'affaire."],
  ["Pour prix de ton passage, je te demanderai 5 reflets.", "Pour prix de ton passage, je te demanderai cinq reflets."],
  ["Quoi !? Tu es encore là ?!", "Quoi ?! Tu es encore là ?!"],
  // cas courants
  ["Nooooon ! Ouiiii !!!", "Non ! Oui !"],
  ["Mouhahahaha ! Hihihi.", "mouha ha ha ! hi hi hi."],
  ["Grrrr... Pfffff.", "Grr… Pff."],
  ["C'est ÉNORME, VRAIMENT énorme.", "C'est énorme, vraiment énorme."],
  ["Il me faut 100 000 kamas et 21 plumes.", "Il me faut cent mille kamas et vingt et un plumes."],
  ["Le 1er jour, 80 Bouftous ; le 2e, 71.", "Le premier jour, quatre-vingts Bouftous ; le deuxième, soixante et onze."],
  ["~ Bienvenue ~ #1", "Bienvenue"],
  ["Ta 5e quête, la 9e et la 21e.", "Ta cinquième quête, la neuvième et la vingt et unième."],
  ["Elle est appelée « aller-retour » : ça va.", "Elle est appelée « aller-retour » : ça va."],
];
const nums = [[0, "zéro"], [17, "dix-sept"], [31, "trente et un"], [76, "soixante-seize"], [81, "quatre-vingt-un"],
  [99, "quatre-vingt-dix-neuf"], [200, "deux cents"], [201, "deux cent un"], [1000, "mille"], [2500, "deux mille cinq cents"],
  [80000, "quatre-vingt mille"], [1000000, "un million"], [3200000, "trois millions deux cent mille"]];

let failed = 0, total = 0;
const check = (name, got, want) => {
  total++; const ok = got === want; if (!ok) failed++;
  console.log(`${ok ? "OK    " : "ÉCHEC "} ${name}${ok ? "" : ` -> ${JSON.stringify(got)} (attendu ${JSON.stringify(want)})`}`);
};
for (const [src, want] of cases) check(src, forSpeech(src), want);
for (const [n, want] of nums) check(String(n), frNumber(n), want);
console.log(`${total - failed}/${total} cas corrects`);
process.exit(failed ? 1 : 0);
