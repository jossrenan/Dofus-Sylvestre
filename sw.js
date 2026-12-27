// Service worker du site en ligne : le site s'ouvre sans connexion après une première visite.
// Pages du site : réseau d'abord, toujours revérifiées auprès du serveur (les mises à jour arrivent tout de suite), copie gardée en secours.
// Page des voix : en-têtes d'isolation ajoutés ici (GitHub Pages ne permet pas d'en régler), pour que les voix
// se calculent sur plusieurs cœurs (~2,3 fois plus vite, mesuré). Le lore n'est pas concerné.
// Bibliothèques et polices (lib/) : copie gardée d'abord, dans un cache à part. Son nom porte une empreinte de lib/
// (posée par build_netlify.py) : une publication ne le vide plus, il ne change que si une bibliothèque change.
// Les modèles de voix (.onnx) ne passent pas ici : la page les garde déjà dans son propre cache (piper-voix-v2).
// Les appels à DofusDB et les images du jeu ne sont pas gardés (la fiche pnj.tsv suffit hors ligne).
const VERSION = "20261228005453";
const PAGES = "sylvestre-pages-" + VERSION;
const LIBS = "sylvestre-libs-5dcc0b0e340a";
const LIB = new URL("lib/", self.location.href).pathname;
// Fiches et moteur des voix aussi : la copie d'avant est effacée à la mise à jour, et hors connexion les voix ne se préparaient plus.
const PRECACHE = ["./", "./index.html", "./personnages.json", "./pnj.tsv", "./fiches.json", "./voix/moteur.js",
  "./voix/prononciation.js", "./lore/", "./lore/index.html"];

self.addEventListener("install", e => {
  // Copies revérifiées auprès du serveur : pas celles du cache du navigateur, qui peuvent dater de la version d'avant.
  e.waitUntil(caches.open(PAGES).then(c => c.addAll(PRECACHE.map(u => new Request(u, { cache: "no-cache" }))))
    .then(reprendreLibs).then(() => self.skipWaiting()));
});

// Nouvelle empreinte (ou premier passage, quand lib/ était rangé avec les pages) : les bibliothèques que ce navigateur
// avait déjà sont reprises du réseau avant la relève ; sinon, jusqu'à la visite suivante, plus de voix hors connexion.
async function reprendreLibs() {
  if (await caches.has(LIBS)) return;
  const urls = new Set();
  for (const k of await caches.keys()) if (k.startsWith("sylvestre-"))
    for (const r of await (await caches.open(k)).keys()) {
      const u = new URL(r.url);
      if (u.origin === self.location.origin && u.pathname.startsWith(LIB)) urls.add(u.href);
    }
  const c = await caches.open(LIBS);
  await Promise.all([...urls].map(u => fetch(u, { cache: "no-cache" }).then(r => r.status === 200 && c.put(u, r)).catch(() => {})));
}

self.addEventListener("activate", e => {
  // Pages d'avant effacées à chaque version ; bibliothèques d'avant seulement si lib/ a changé (et sylvestre-libs-v1, du temps des CDN).
  const vieux = k => k.startsWith("sylvestre-pages-") ? k !== PAGES : k.startsWith("sylvestre-libs-") && k !== LIBS;
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(vieux).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Isolation : la page des voix, et les moteurs qu'elle lance (lecture des bulles, calcul des voix), qui
// doivent porter le même réglage. « credentialless » : les images de DofusDB restent affichées (sans cookies).
function aIsoler(req, url) {
  if (req.destination === "worker") return true;
  if (req.mode !== "navigate") return false;
  const base = new URL(self.registration.scope).pathname;
  return url.pathname === base || url.pathname === base + "index.html";
}
function isole(r) {
  if (!r || r.type === "opaqueredirect" || r.status === 0) return r;
  const h = new Headers(r.headers);
  h.set("Cross-Origin-Opener-Policy", "same-origin");
  h.set("Cross-Origin-Embedder-Policy", "credentialless");
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;   // DofusDB et les autres sites : rien de gardé
  if (url.pathname.endsWith(".onnx") || url.pathname.endsWith(".onnx.json")) return;
  const iso = aIsoler(req, url) ? isole : (r => r);
  if (url.pathname.startsWith(LIB)) {
    // Copie gardée d'abord. Sinon réseau, revérifié : une vieille copie du navigateur serait rangée sous la nouvelle empreinte.
    // Rangée sans isolation : elle est ajoutée à chaque envoi, quand un moteur (worker) demande le fichier.
    e.respondWith(caches.match(req, { cacheName: LIBS, ignoreVary: true }).then(hit => hit || fetch(req, { cache: "no-cache" }).then(r => {
      if (r.status === 200) { const copy = r.clone(); caches.open(LIBS).then(c => c.put(req, copy)).catch(() => {}); }
      return r;
    })).then(iso));
    return;
  }
  e.respondWith(fetch(req, { cache: "no-cache" }).then(r => {   // revérifie toujours auprès du serveur : pas de vieille copie du navigateur
    if (r.ok) { const copy = r.clone(); caches.open(PAGES).then(c => c.put(req, copy)); }
    return iso(r);
  }).catch(() => caches.match(req, { ignoreSearch: true }).then(r => r ? iso(r) : Response.error())));
});
