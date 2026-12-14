"""Sert le site (lore + page « Voix des PNJ ») sur http://localhost:8000, et rien d'autre.

Remplace « python -m http.server », qui servait tout le dossier du projet (dont .git,
le cache et les notes). Ici :
- seules les pages du site sont servies (liste ci-dessous) ;
- l'en-tête Host doit être localhost:8000 ou 127.0.0.1:8000, ce qui bloque les sites
  qui tenteraient de lire ce serveur par « DNS rebinding ».
"""

import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
PORT = 8000
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
FILES = {
    "/Site_lore_Dofus_Sylvestre.html": "Site_lore_Dofus_Sylvestre.html",
    "/prototype-ocr/": "prototype-ocr/index.html",
    "/prototype-web/": "prototype-web/index.html",
    "/prototype-ocr/index.html": "prototype-ocr/index.html",
    "/prototype-ocr/personnages.json": "prototype-ocr/personnages.json",
}
REDIRECTS = {"/": "/Site_lore_Dofus_Sylvestre.html", "/prototype-ocr": "/prototype-ocr/", "/prototype-web": "/prototype-web/"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8", head_only=False, extra=()):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def do_GET(self, head_only=False):
        if self.headers.get("Host") not in HOSTS:
            return self._send(403, "Hôte refusé.".encode(), head_only=head_only)
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path in REDIRECTS:
            return self._send(302, head_only=head_only, extra=[("Location", REDIRECTS[path])])
        rel = FILES.get(path)
        if rel is None:
            return self._send(404, "Introuvable.".encode(), head_only=head_only)
        f = ROOT / rel
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype == "application/json":
            ctype += "; charset=utf-8"
        self._send(200, f.read_bytes(), ctype, head_only)

    def do_HEAD(self):
        self.do_GET(head_only=True)

    def log_message(self, *args):
        pass


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    srv.daemon_threads = True
    print(f"Site sur http://localhost:{PORT}/ (Ctrl+C pour arrêter).", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
