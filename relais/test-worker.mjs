// Essais du relais sans réseau : GitHub et l'espace KV sont simulés en mémoire.
// Lancer depuis la racine du dépôt : node relais/test-worker.mjs
import worker from "./worker.js";
import assert from "node:assert/strict";

const ORIGINE = "https://jossrenan.github.io";
let depot, appels, conflitsAForcer, kvData;

function remettre() {
  depot = new Map(); appels = []; conflitsAForcer = 0; kvData = new Map();
}
const kv = { get: async k => kvData.get(k) ?? null, put: async (k, v) => { kvData.set(k, v); } };
const env = () => ({ REPO: "jossrenan/Dofus-Sylvestre-retours", BRANCH: "main", ORIGINE, GITHUB_TOKEN: "jeton-factice", LIMITES: kv });
const b64 = t => Buffer.from(t, "utf8").toString("base64");
const texte = p => Buffer.from(depot.get(p).content, "base64").toString("utf8");
const MOIS = new Date().toISOString().slice(0, 7);
const REP = `repliques-${MOIS}.txt`, BUL = `bulles-${MOIS}.txt`;

// Faux GitHub : GET (lecture, sha) et PUT (création / mise à jour, conflit si le sha ne correspond pas).
globalThis.fetch = async (url, opts = {}) => {
  const u = new URL(url);
  assert.equal(u.hostname, "api.github.com", "aucun appel réseau ailleurs que vers GitHub simulé");
  const chemin = decodeURIComponent(u.pathname.replace("/repos/jossrenan/Dofus-Sylvestre-retours/contents/", ""));
  const methode = opts.method || "GET";
  appels.push(`${methode} ${chemin}`);
  assert.equal(opts.headers.Authorization, "Bearer jeton-factice");
  if (methode === "GET") {
    const f = depot.get(chemin);
    if (!f) return new Response(JSON.stringify({ message: "Not Found" }), { status: 404 });
    return Response.json({ sha: f.sha, encoding: "base64", content: f.content.replace(/(.{60})/g, "$1\n"), size: 1 });
  }
  const corps = JSON.parse(opts.body);
  assert.equal(corps.committer.name, "Relais des retours");
  assert.ok(!/publier/i.test(corps.message), "jamais de mot-clé de publication dans le message");
  if (conflitsAForcer > 0) { conflitsAForcer--; return new Response(JSON.stringify({ message: "conflict" }), { status: 409 }); }
  const f = depot.get(chemin);
  if (f && corps.sha !== f.sha) return new Response(JSON.stringify({ message: "sha does not match" }), { status: 409 });
  if (!f && corps.sha) return new Response(JSON.stringify({ message: "Not Found" }), { status: 404 });
  if (f && !corps.sha) return new Response(JSON.stringify({ message: "\"sha\" wasn't supplied." }), { status: 422 });
  depot.set(chemin, { content: corps.content, sha: "sha" + Math.random().toString(16).slice(2) });
  return Response.json({ content: { path: chemin } }, { status: f ? 200 : 201 });
};

async function envoyer(chemin, corps, { origine = ORIGINE, type = "application/json", ip = "1.2.3.4", e = env(), methode = "POST" } = {}) {
  const h = { "CF-Connecting-IP": ip };
  if (origine) h.Origin = origine;
  if (type) h["Content-Type"] = type;
  const req = new Request("https://relais.exemple.workers.dev" + chemin, {
    method: methode, headers: h, body: methode === "POST" ? (typeof corps === "string" ? corps : JSON.stringify(corps)) : undefined
  });
  const r = await worker.fetch(req, e, {});
  const j = r.status === 204 || methode === "OPTIONS" ? null : await r.json();
  return { r, j };
}

const replique = { repliques: [
  { bulle: "Bonjour, aventurier.", pnj: "Otomaï", lu: "Bonjour, aventurier." },
  { bulle: "Le Dofus Sylvestre\n*sourit*", pnj: "Ilyzaelle", lu: "Le Dofus Sylvestre" }
], choix: 1, mot: "Sylvestre", commentaire: "Le « y »\u0007 sonne mal\nDate : faux bloc" };

const tests = [];
const test = (nom, f) => tests.push([nom, f]);

test("création du fichier du mois puis ajout d'un second bloc", async () => {
  let { r, j } = await envoyer("/replique", replique);
  assert.equal(r.status, 200); assert.deepEqual(j, { ok: true });
  assert.equal(r.headers.get("Access-Control-Allow-Origin"), ORIGINE);
  const t1 = texte(REP);
  assert.match(t1, /^Date : \d{4}-\d\d-\d\d \d\d:\d\d UTC\nType : prononciation\nPNJ : Ilyzaelle\nBulle : « Le Dofus Sylvestre \*sourit\* »\nLu : « Le Dofus Sylvestre »\nMot : Sylvestre\nCommentaire : Le « y » sonne mal Date : faux bloc\n$/);
  ({ r, j } = await envoyer("/replique", { ...replique, choix: 0, mot: "", commentaire: "" }));
  assert.equal(r.status, 200);
  const blocs = texte(REP).split("\n\n");
  assert.equal(blocs.length, 2);
  assert.match(blocs[1], /PNJ : Otomaï\nBulle : « Bonjour, aventurier\. »\nLu : « Bonjour, aventurier\. »\nMot : —\nCommentaire : —\n$/);
  assert.ok(!texte(REP).includes("1.2.3.4"), "l'adresse IP n'est jamais écrite");
});

test("conflit 409 : relecture et nouvel essai", async () => {
  await envoyer("/replique", replique);
  conflitsAForcer = 2;
  const { r, j } = await envoyer("/replique", replique);
  assert.equal(r.status, 200, JSON.stringify(j));
  assert.equal(texte(REP).split("\n\n").length, 2);
  assert.equal(appels.filter(a => a.startsWith("PUT")).length, 4);   // 1 + (2 refusés + 1 réussi)
});

test("conflits sans fin : erreur claire", async () => {
  conflitsAForcer = 99;
  const { r, j } = await envoyer("/replique", replique);
  assert.equal(r.status, 502); assert.equal(j.ok, false); assert.match(j.erreur, /réessaie/);
});

test("création concurrente (422 « sha ») : nouvel essai", async () => {
  // le premier GET ne voit pas le fichier, qui est créé juste avant le PUT
  const vraiFetch = globalThis.fetch; let premier = true;
  globalThis.fetch = async (url, opts = {}) => {
    if (premier && (opts.method || "GET") === "GET") {
      premier = false;
      const r = await vraiFetch(url, opts);
      depot.set(REP, { content: b64("Date : avant\n"), sha: "shaX" });
      return r;
    }
    return vraiFetch(url, opts);
  };
  try {
    const { r } = await envoyer("/replique", replique);
    assert.equal(r.status, 200);
    assert.equal(texte(REP).split("\n\n").length, 2);
  } finally { globalThis.fetch = vraiFetch; }
});

test("bulle avec image : image créée et chemin noté", async () => {
  const jpeg = Buffer.concat([Buffer.from([0xFF, 0xD8, 0xFF, 0xE0]), Buffer.alloc(2000, 7)]).toString("base64");
  const { r, j } = await envoyer("/bulle", { pnj: "Gardien", position: "[4,-18]", commentaire: "rien n'est lu", image: "data:image/jpeg;base64," + jpeg });
  assert.equal(r.status, 200, JSON.stringify(j));
  const img = [...depot.keys()].find(k => k.startsWith("images/"));
  assert.match(img, /^images\/\d{4}-\d\d-\d\dT\d\d-\d\d-\d\dZ-[0-9a-f]{6}\.jpg$/);
  assert.equal(depot.get(img).content, jpeg);
  assert.match(texte(BUL), new RegExp(`Type : bulle non repérée\\nPNJ : Gardien\\nPosition : \\[4,-18\\]\\nCommentaire : rien n'est lu\\nImage : ${img.replace(/[.]/g, "\\.")}\\n$`));
});

test("bulle sans image", async () => {
  const { r } = await envoyer("/bulle", { pnj: "", position: "", commentaire: "bulle du Tofu ignorée" });
  assert.equal(r.status, 200);
  assert.match(texte(BUL), /PNJ : —\nPosition : —\nCommentaire : bulle du Tofu ignorée\nImage : —\n$/);
});

test("validation des champs", async () => {
  const cas = [
    ["/replique", { ...replique, repliques: [] }, /une à trois/],
    ["/replique", { ...replique, repliques: [...replique.repliques, ...replique.repliques] }, /une à trois/],
    ["/replique", { ...replique, choix: 2 }, /Choix/],
    ["/replique", { ...replique, choix: "1.5" }, /Choix/],
    ["/replique", { ...replique, commentaire: "x".repeat(501) }, /Commentaire trop long/],
    ["/replique", { ...replique, mot: { a: 1 } }, /texte attendu/],
    ["/replique", { ...replique, repliques: [{ bulle: "  ", pnj: "a", lu: "b" }], choix: 0 }, /manquant/],
    ["/bulle", { pnj: "a".repeat(81) }, /trop long/],
    ["/bulle", { position: "201,3" }, /Position invalide/],
    ["/bulle", { position: "4.5,3" }, /Position invalide/],
    ["/bulle", { position: "abc" }, /Position invalide/],
    ["/bulle", {}, /vide/],
    ["/bulle", { pnj: "a", image: "data:image/png;base64,iVBORw0KGgo=" }, /JPEG/],
    ["/bulle", { pnj: "a", image: "data:image/jpeg;base64,AAAAAAAA" }, /JPEG/],
    ["/bulle", { pnj: "a", image: "data:image/jpeg;base64,/9j/" + "A".repeat(560000) }, /trop lourde/],
  ];
  for (const [chemin, corps, attendu] of cas) {
    const { r, j } = await envoyer(chemin, corps);
    assert.equal(r.status, 400, `${chemin} ${JSON.stringify(corps).slice(0, 80)} -> ${r.status} ${JSON.stringify(j)}`);
    assert.equal(j.ok, false); assert.match(j.erreur, attendu);
  }
  assert.equal(depot.size, 0, "rien n'est écrit quand c'est refusé");
  assert.equal(kvData.size, 0, "un envoi refusé ne compte pas dans la limite");
});

test("position acceptée sous plusieurs formes", async () => {
  for (const p of ["4,-18", "[4, -18]", "-200;200"]) {
    const { r } = await envoyer("/bulle", { position: p });
    assert.equal(r.status, 200, p);
  }
  assert.match(texte(BUL), /Position : \[-200,200\]/);
});

test("JSON seulement, corps limité, méthode et adresse", async () => {
  let { r, j } = await envoyer("/replique", replique, { type: "text/plain" });
  assert.equal(r.status, 415); assert.equal(j.ok, false);
  ({ r, j } = await envoyer("/replique", "{pas du json", {}));
  assert.equal(r.status, 400); assert.match(j.erreur, /JSON/);
  ({ r, j } = await envoyer("/replique", "[1,2]", {}));
  assert.equal(r.status, 400);
  ({ r, j } = await envoyer("/replique", { ...replique, commentaire: "x".repeat(40000) }));
  assert.equal(r.status, 413);
  ({ r, j } = await envoyer("/replique", null, { methode: "GET" }));
  assert.equal(r.status, 405);
  ({ r, j } = await envoyer("/autre", replique));
  assert.equal(r.status, 404);
  assert.equal(depot.size, 0);
});

test("CORS : seule l'origine du site", async () => {
  let { r } = await envoyer("/replique", null, { methode: "OPTIONS" });
  assert.equal(r.status, 204);
  assert.equal(r.headers.get("Access-Control-Allow-Origin"), ORIGINE);
  assert.match(r.headers.get("Access-Control-Allow-Methods"), /POST/);
  assert.match(r.headers.get("Access-Control-Allow-Headers"), /Content-Type/);
  ({ r } = await envoyer("/replique", null, { methode: "OPTIONS", origine: "https://mechant.example" }));
  assert.equal(r.status, 403); assert.equal(r.headers.get("Access-Control-Allow-Origin"), null);
  let j;
  ({ r, j } = await envoyer("/replique", replique, { origine: "https://mechant.example" }));
  assert.equal(r.status, 403); assert.equal(r.headers.get("Access-Control-Allow-Origin"), null); assert.equal(j.ok, false);
  ({ r } = await envoyer("/replique", replique, { origine: null }));
  assert.equal(r.status, 403);
  assert.equal(depot.size, 0);
});

test("pot de miel : faux succès, rien d'écrit", async () => {
  const { r, j } = await envoyer("/replique", { ...replique, piege: "http://spam" });
  assert.equal(r.status, 200); assert.deepEqual(j, { ok: true });
  assert.equal(depot.size, 0); assert.equal(appels.length, 0);
});

test("limite : 10 par heure et par adresse, empreinte au lieu de l'IP", async () => {
  for (let i = 0; i < 10; i++) assert.equal((await envoyer("/bulle", { commentaire: "n" + i })).r.status, 200);
  const { r, j } = await envoyer("/bulle", { commentaire: "de trop" });
  assert.equal(r.status, 429); assert.match(j.erreur, /une heure/);
  assert.equal((await envoyer("/bulle", { commentaire: "autre joueur" }, { ip: "5.6.7.8" })).r.status, 200);
  for (const k of kvData.keys()) assert.ok(!k.includes("1.2.3.4") && !k.includes("5.6.7.8"), "pas d'IP dans les clés : " + k);
  assert.equal(texte(BUL).split("\n\n").length, 11);
});

test("limite du jour pour tout le monde", async () => {
  const e = { ...env(), LIMITE_JOUR: "3" };
  for (let i = 0; i < 3; i++) assert.equal((await envoyer("/bulle", { commentaire: "j" + i }, { ip: "9.9.9." + i, e })).r.status, 200);
  const { r, j } = await envoyer("/bulle", { commentaire: "j4" }, { ip: "9.9.9.9", e });
  assert.equal(r.status, 429); assert.match(j.erreur, /demain/);
});

test("KV en panne : refus prudent", async () => {
  const e = { ...env(), LIMITES: { get: async () => { throw new Error("quota"); }, put: async () => {} } };
  const { r, j } = await envoyer("/bulle", { commentaire: "x" }, { e });
  assert.equal(r.status, 429); assert.match(j.erreur, /saturé/); assert.equal(depot.size, 0);
});

test("jeton refusé par GitHub : message clair", async () => {
  const vraiFetch = globalThis.fetch;
  globalThis.fetch = async () => new Response(JSON.stringify({ message: "Bad credentials" }), { status: 401 });
  try {
    const { r, j } = await envoyer("/replique", replique);
    assert.equal(r.status, 502); assert.match(j.erreur, /jeton GitHub refusé/);
  } finally { globalThis.fetch = vraiFetch; }
});

test("relais sans jeton : mal configuré", async () => {
  const { r, j } = await envoyer("/replique", replique, { e: { ...env(), GITHUB_TOKEN: "" } });
  assert.equal(r.status, 500); assert.match(j.erreur, /mal configuré/);
});

test("accents et texte long relus correctement (base64 UTF-8)", async () => {
  depot.set(REP, { content: b64("Date : ancien bloc « é à ç »\n\n\n"), sha: "s0" });
  await envoyer("/replique", replique);
  const t = texte(REP);
  assert.ok(t.startsWith("Date : ancien bloc « é à ç »\n\nDate : "), t.slice(0, 80));
});

test("espace KV absent : refus (jamais d'envoi sans limite)", async () => {
  const e = { ...env() }; delete e.LIMITES;
  const { r, j } = await envoyer("/bulle", { commentaire: "x" }, { e });
  assert.equal(r.status, 500); assert.match(j.erreur, /LIMITES manquant/); assert.equal(depot.size, 0);
  const essai = await envoyer("/bulle", { commentaire: "x" }, { e: { ...e, ESSAI: "1" } });
  assert.equal(essai.r.status, 200, "mémoire seulement en mode essai");
});

test("empreinte salée : ni l'IP ni son SHA-256 simple dans les clés", async () => {
  await envoyer("/bulle", { commentaire: "x" });
  const { createHash } = await import("node:crypto");
  const heure = Math.floor(Date.now() / 3600000);
  const simple = createHash("sha256").update(`1.2.3.4|${heure}`).digest("hex").slice(0, 32);
  const cles = [...kvData.keys()];
  assert.ok(cles.some(k => k.startsWith("ip-")));
  assert.ok(!cles.some(k => k.includes(simple) || k.includes("1.2.3.4")), cles.join(", "));
});

test("IPv6 : comptée par bloc /64", async () => {
  const e = { ...env(), LIMITE_HEURE: "2" };
  assert.equal((await envoyer("/bulle", { commentaire: "a" }, { ip: "2001:db8:1:2::1", e })).r.status, 200);
  assert.equal((await envoyer("/bulle", { commentaire: "b" }, { ip: "2001:0db8:0001:0002:ffff:eeee:dddd:cccc", e })).r.status, 200);
  const { r } = await envoyer("/bulle", { commentaire: "c" }, { ip: "2001:db8:1:2:aaaa::9", e });
  assert.equal(r.status, 429, "même /64, autre adresse : déjà compté");
  assert.equal((await envoyer("/bulle", { commentaire: "d" }, { ip: "2001:db8:1:3::1", e })).r.status, 200, "autre /64");
});

test("réglages : 0 veut dire 0", async () => {
  const { r } = await envoyer("/bulle", { commentaire: "x" }, { e: { ...env(), LIMITE_HEURE: "0" } });
  assert.equal(r.status, 429);
  assert.equal((await envoyer("/bulle", { commentaire: "x" }, { e: { ...env(), LIMITE_HEURE: "n'importe quoi" } })).r.status, 200, "valeur illisible : défaut");
});

const jpeg = () => "data:image/jpeg;base64," + Buffer.concat([Buffer.from([0xFF, 0xD8, 0xFF, 0xE0]), Buffer.alloc(300, 7)]).toString("base64");
test("images : limite du jour à part, le texte seul passe encore", async () => {
  const e = { ...env(), LIMITE_IMAGES_JOUR: "2" };
  for (let i = 0; i < 2; i++) assert.equal((await envoyer("/bulle", { pnj: "p" + i, image: jpeg() }, { ip: "8.8.8." + i, e })).r.status, 200);
  const { r, j } = await envoyer("/bulle", { pnj: "p3", image: jpeg() }, { ip: "8.8.8.3", e });
  assert.equal(r.status, 429); assert.match(j.erreur, /sans l'image/);
  assert.equal((await envoyer("/bulle", { pnj: "p3" }, { ip: "8.8.8.3", e })).r.status, 200);
  assert.equal([...depot.keys()].filter(k => k.startsWith("images/")).length, 2);
});

test("image : conflit 409 puis réussite", async () => {
  conflitsAForcer = 1;
  const { r, j } = await envoyer("/bulle", { pnj: "p", image: jpeg() });
  assert.equal(r.status, 200, JSON.stringify(j));
  assert.equal([...depot.keys()].filter(k => k.startsWith("images/")).length, 1);
  assert.match(texte(BUL), /Image : images\//);
});

test("compteur du jour qui refuse l'écriture : l'envoi passe quand même", async () => {
  const e = { ...env(), LIMITES: { get: async k => kvData.get(k) ?? null,
    put: async (k, v) => { if (k.startsWith("jour-")) throw new Error("1 écriture par seconde"); kvData.set(k, v); } } };
  const { r } = await envoyer("/bulle", { commentaire: "x" }, { e });
  assert.equal(r.status, 200);
});

test("caractères invisibles retirés", async () => {
  await envoyer("/replique", { ...replique, choix: 0, commentaire: "a\u200Bb\u202Ec\u2066d\uFEFFe" });
  assert.match(texte(REP), /Commentaire : abcde\n$/);
});

test("corps sans taille annoncée : lecture arrêtée à la limite", async () => {
  const gros = JSON.stringify({ ...replique, commentaire: "x".repeat(40000) });
  const flux = new ReadableStream({ start(c) { for (let i = 0; i < gros.length; i += 4096) c.enqueue(new TextEncoder().encode(gros.slice(i, i + 4096))); c.close(); } });
  const req = new Request("https://relais.exemple.workers.dev/replique", { method: "POST", duplex: "half", body: flux,
    headers: { Origin: ORIGINE, "Content-Type": "application/json", "CF-Connecting-IP": "1.2.3.4" } });
  assert.equal(req.headers.get("Content-Length"), null);
  const r = await worker.fetch(req, env(), {});
  assert.equal(r.status, 413); assert.equal(depot.size, 0);
});

let echecs = 0;
for (const [nom, f] of tests) {
  remettre();
  try { await f(); console.log("ok   " + nom); }
  catch (e) { echecs++; console.log("ÉCHEC " + nom + "\n     " + (e.stack || e).toString().split("\n").slice(0, 3).join("\n     ")); }
}
console.log(echecs ? `${echecs} essai(s) en échec sur ${tests.length}` : `${tests.length} essais réussis`);
process.exit(echecs ? 1 : 0);
