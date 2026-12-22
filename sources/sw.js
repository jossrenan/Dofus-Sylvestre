// Service worker du site en ligne : le site s'ouvre sans connexion après une première visite.
// Pages du site : réseau d'abord, toujours revérifiées auprès du serveur (les mises à jour arrivent tout de suite), copie gardée en secours.
// Page des voix : en-têtes d'isolation ajoutés ici (GitHub Pages ne permet pas d'en régler), pour que les voix
// se calculent sur plusieurs cœurs (~2,3 fois plus vite, mesuré). Le lore n'est pas concerné.
// Bibliothèques (jsdelivr) et polices : copie gardée d'abord (adresses versionnées).
// Les modèles de voix (.onnx) ne passent pas ici : la page les garde déjà dans son propre cache (piper-voix-v1).
// Les appels à DofusDB et les images du jeu ne sont pas gardés (la fiche pnj.tsv suffit hors ligne).
const VERSION = "__VERSION__";
const PAGES = "sylvestre-pages-" + VERSION;
const LIBS = "sylvestre-libs-v1";
const PRECACHE = ["./", "./index.html", "./personnages.json", "./pnj.tsv", "./lore/", "./lore/index.html"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(PAGES).then(c => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("sylvestre-pages-") && k !== PAGES).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const LIB_HOSTS = ["cdn.jsdelivr.net", "fonts.googleapis.com", "fonts.gstatic.com"];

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
  if (url.pathname.endsWith(".onnx") || url.pathname.endsWith(".onnx.json")) return;
  if (url.origin === self.location.origin) {
    const iso = aIsoler(req, url) ? isole : (r => r);
    e.respondWith(fetch(req, { cache: "no-cache" }).then(r => {   // revérifie toujours auprès du serveur : pas de vieille copie du navigateur
      if (r.ok) { const copy = r.clone(); caches.open(PAGES).then(c => c.put(req, copy)); }
      return iso(r);
    }).catch(() => caches.match(req, { ignoreSearch: true }).then(r => r ? iso(r) : Response.error())));
    return;
  }
  if (LIB_HOSTS.includes(url.hostname)) {
    e.respondWith(caches.open(LIBS).then(c => c.match(req).then(hit => hit || fetch(req).then(r => {
      if (r.ok || r.type === "opaque") c.put(req, r.clone());
      return r;
    }))));
  }
});
