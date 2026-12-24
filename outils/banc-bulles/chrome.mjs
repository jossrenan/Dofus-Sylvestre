// Outils communs du banc des bulles : Chrome sans fenêtre piloté par CDP, petit serveur de fichiers sur 127.0.0.2.
// Rien n'est envoyé ailleurs que sur la machine (sauf les requêtes que la page fait elle-même à DofusDB).
import { spawn, execFileSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const ICI = path.dirname(fileURLToPath(import.meta.url));
export const RACINE = path.resolve(ICI, "..", "..");
export const DONNEES = path.join(RACINE, "tts-server", "cache", "banc-bulles");   // exclu de git (tts-server/cache/)
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const attendre = ms => new Promise(r => setTimeout(r, ms));
export { attendre };

// Chrome sans fenêtre, profil neuf (chemin absolu : sinon Chrome se rattache au profil habituel).
export async function lancerChrome(port, profil) {
  profil = path.resolve(profil);
  fs.rmSync(profil, { recursive: true, force: true }); fs.mkdirSync(profil, { recursive: true });
  const p = spawn(CHROME, ["--headless=new", "--disable-extensions", "--no-first-run", "--no-default-browser-check",
    "--autoplay-policy=no-user-gesture-required", "--window-size=1280,800", `--remote-debugging-port=${port}`,
    `--user-data-dir=${profil}`, "about:blank"], { stdio: "ignore" });
  for (let i = 0; i < 60; i++) {
    try { if ((await fetch(`http://127.0.0.1:${port}/json/version`)).ok) break; } catch (e) { /* pas encore prêt */ }
    await attendre(250);
  }
  return {
    pid: p.pid,
    // Ce Chrome seulement (son PID et ses processus enfants), puis son profil (effacé quand Chrome a lâché ses fichiers).
    async arreter() {
      try { execFileSync("taskkill", ["/PID", String(p.pid), "/T", "/F"], { stdio: "ignore" }); } catch (e) { /* déjà arrêté */ }
      for (let i = 0; i < 60; i++) {   // Windows lâche les fichiers du profil quelques secondes après l'arrêt
        try { fs.rmSync(profil, { recursive: true, force: true }); return; } catch (e) { await attendre(500); }
      }
      console.log(`(profil de Chrome non effacé, à supprimer à la main : ${profil})`);
    }
  };
}

// Onglet piloté par CDP.
export async function onglet(port) {
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((ok, ko) => { ws.onopen = ok; ws.onerror = ko; });
  let id = 0; const enAttente = new Map(), journal = [];
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id) { enAttente.get(d.id)?.(d); enAttente.delete(d.id); }
    else if (d.method === "Runtime.exceptionThrown") journal.push("EXC " + (d.params.exceptionDetails.exception?.description || ""));
    else if (d.method === "Log.entryAdded" && d.params.entry.level === "error") journal.push(d.params.entry.text + " " + (d.params.entry.url || ""));
  };
  const envoyer = (method, params = {}) => new Promise(r => { const i = ++id; enAttente.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  for (const m of ["Page.enable", "Runtime.enable", "Log.enable", "DOM.enable"]) await envoyer(m);
  const evaluer = async e => {
    const r = await envoyer("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true, userGesture: true });
    if (r.error) throw new Error(r.error.message);
    if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text);
    return r.result.result.value;
  };
  return {
    envoyer, evaluer, journal,
    async aller(url, ms = 4000) { await envoyer("Page.navigate", { url }); await attendre(ms); },
    // Fichier choisi dans un <input type="file"> comme le ferait le joueur.
    async choisirFichier(selecteur, fichier) {
      const doc = await envoyer("DOM.getDocument", { depth: 0 });
      const n = await envoyer("DOM.querySelector", { nodeId: doc.result.root.nodeId, selector: selecteur });
      const r = await envoyer("DOM.setFileInputFiles", { nodeId: n.result.nodeId, files: [path.resolve(fichier)] });
      if (r.error) throw new Error(r.error.message);
    },
    async fermer() { try { await fetch(`http://127.0.0.1:${port}/json/close/${t.id}`); } catch (e) { /* déjà fermé */ } ws.close(); }
  };
}

// Serveur de fichiers statiques sur 127.0.0.2 (la page s'y croit « en ligne », comme sur GitHub Pages).
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm",
  ".json": "application/json", ".tsv": "text/tab-separated-values; charset=utf-8", ".css": "text/css", ".png": "image/png",
  ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".onnx": "application/octet-stream", ".gz": "application/gzip", ".woff2": "font/woff2" };
export function servir(dossier) {
  dossier = path.resolve(dossier);
  const srv = http.createServer((req, res) => {
    let chemin = decodeURIComponent(new URL(req.url, "http://x").pathname);
    let f = path.resolve(dossier, "." + chemin);
    if (!f.startsWith(dossier)) { res.writeHead(403); return res.end(); }
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
    if (!fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "Content-Type": TYPES[path.extname(f).toLowerCase()] || "application/octet-stream", "Cache-Control": "no-store" });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise(ok => srv.listen(0, "127.0.0.2", () => ok({ url: `http://127.0.0.2:${srv.address().port}/`, fermer: () => srv.close() })));
}

export function portLibre() {
  return new Promise(ok => { const s = http.createServer(); s.listen(0, "127.0.0.1", () => { const p = s.address().port; s.close(() => ok(p)); }); });
}
