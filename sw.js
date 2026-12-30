// Remplace le service worker de l'ancien site : efface ses copies (pages, bibliothèques, voix), puis se retire.
// Seulement les siennes : d'autres sites partagent cette adresse.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(
  caches.keys()
    .then(noms => Promise.all(noms.filter(n => n.startsWith("sylvestre-") || n.startsWith("piper-voix")).map(n => caches.delete(n))))
    .then(() => self.registration.unregister())));
