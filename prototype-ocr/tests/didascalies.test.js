// Test du repérage des didascalies (*…*), sans navigateur.
// Lancer depuis le dossier du projet : node prototype-ocr/tests/didascalies.test.js
// Les cas « réel » sont des sorties de Tesseract sur une vraie capture (dialogue de Tiama),
// à plusieurs tailles de fenêtre : l'OCR y rate les astérisques de différentes façons.

const fs = require("fs");
const path = require("path");

const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const js = html.match(/<script>([\s\S]*)<\/script>/)[1];
const fn = name => js.match(new RegExp("\\nfunction " + name + "\\([\\s\\S]*?\\n}\\n"))[0];
const code = js.match(/\nconst MARK_START.*\n/)[0] +
  ["cleanText", "narrationCues", "isNarrationPara", "isNarrationLine", "stripMarks", "toSentences", "splitSentences"]
    .map(fn).join("") + fn("quickStart") + "\nreturn { cleanText, toSentences, quickStart };";
const { cleanText, toSentences, quickStart } = new Function(code)();

const TIAMA = "Voilà... Toi et ton ami... vous savez tout désormais, ou presque.\nLes eaux de la source se tarissent depuis cet affrontement.\n";
const cases = [
  ["réel, 100 %", "*la voix de Tiama se fait de plus en plus faible*\n\n" + TIAMA, true],
  ["réel, 75 % (« * » final lu « \" »)", "*la voix de Tiama se fait de plus en plus faible\"\n\n" + TIAMA, true],
  ["réel, 50 %", "*la voix de Tlama se fait de plus en plus faible\"\n\nVoilà. Toi et ton ami. vous savez tout désormais, où presque.\n", true],
  ["réel, sans prétraitement (« ‘ », pas de ligne vide)", "‘a voix de Tiama se fait de plus en plus faible*\nvoi. Toit ton ami vous savez tout désormais, où presque.\n", true],
  ["deux astérisques perdus", "la voix de Tiama se fait de plus en plus faible\n\nVoilà... Toi et ton ami... vous savez tout.", true],
  ["*…* au milieu d'une réplique", "Voilà. *il tousse* Reprenons.", true],
  ["réplique finissant par un guillemet", "Il m'a dit : \"fuyez\"\n\nEt je suis parti.", false],
  ["retour à la ligne en minuscule", "Notre gardien, souillé par la corruption, est scellé dans les eaux\ndu lac.", false],
  ["Draconiros, sans didascalie", "Rêve le monde, mortel. Ignore ce pâle reflet que l'on nomme réalité : rêve\nle monde tel qu'il est vraiment.", false],
  // Cas réel signalé en jeu : l'OCR a mis une ligne vide au milieu de la phrase.
  ["Draconiros, ligne vide au milieu de la phrase", "Rêve le monde, mortel. Ignore ce pâle reflet que l'on nomme réalité : rêve\n\nle monde tel qu'il est vraiment.", false],
  ["didascalie (astérisques perdus) après une phrase finie", "Voilà, c'est fini.\n\nla voix de Tiama se fait de plus en plus faible", true],
];

let failed = 0;
for (const [name, raw, wantNarr] of cases) {
  const items = toSentences(cleanText(raw));
  const narr = items.filter(i => i.narr).map(i => i.text);
  // Aucune réplique ne doit partir au narrateur (elles commencent par une majuscule).
  // Aucun texte ne doit se perdre : tout ce qui n'est pas didascalie doit rester dans les répliques.
  const spoken = items.filter(i => !i.narr).map(i => i.text).join(" ");
  const lost = !wantNarr && /vraiment/.test(raw) && !/vraiment/.test(spoken);
  const ok = (narr.length > 0) === wantNarr && !narr.some(t => /^[A-ZÀ-Ý]/.test(t)) && !lost;
  if (!ok) failed++;
  console.log(`${ok ? "OK    " : "ÉCHEC "} ${name} -> narrateur : ${JSON.stringify(narr)}`);
}
// Démarrage rapide : une longue première phrase est coupée à sa première pause, sans rien perdre
const longue = { text: "Ignore ce pâle reflet que l'on nomme réalité : rêve le monde tel qu'il est vraiment, sans crainte.", narr: false };
const parts = quickStart(longue);
const okQ = parts.length === 2 && parts[0].text.endsWith(":") && parts.map(p => p.text).join(" ") === longue.text;
const okC = quickStart({ text: "Rêve le monde, mortel.", narr: false }).length === 1;
for (const [n, ok, v] of [["longue première phrase coupée à la pause", okQ, parts.map(p => p.text)], ["phrase courte gardée entière", okC, ""]]) {
  if (!ok) failed++;
  console.log(`${ok ? "OK    " : "ÉCHEC "} ${n} ${ok ? "" : JSON.stringify(v)}`);
}
console.log(`${cases.length + 2 - failed}/${cases.length + 2} cas corrects`);
process.exit(failed ? 1 : 0);
