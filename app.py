"""Serveur web local : bibliothèque standard Python + modèles scikit-learn."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import mimetypes
import webbrowser
from threading import Timer

from src.portable import load_artifacts, predict

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"


def make_handler(artifact, metrics):
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, data, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def json_response(self, status, obj):
            self.respond(status, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def do_GET(self):
            if self.path == "/api/metrics":
                self.json_response(200, metrics)
                return
            files = {"/": "index.html", "/style.css": "style.css", "/app.js": "app.js"}
            if self.path not in files:
                self.json_response(404, {"error": "Page introuvable."})
                return
            file = STATIC / files[self.path]
            self.respond(200, file.read_bytes(), (mimetypes.guess_type(file)[0] or "text/plain") + "; charset=utf-8")

        def do_POST(self):
            if self.path != "/api/predict":
                self.json_response(404, {"error": "Route introuvable."})
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 8192:
                    raise ValueError("Requête invalide.")
                payload = json.loads(self.rfile.read(size))
                self.json_response(200, predict(payload, artifact))
            except (ValueError, TypeError) as exc:
                self.json_response(400, {"error": str(exc)})

    return Handler


def main():
    parser = argparse.ArgumentParser(description="SmartStudent — serveur local")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--open-browser", action="store_true", help="Ouvrir le tableau de bord automatiquement")
    args = parser.parse_args()
    # Paramètres appris exportés en JSON : aucune dépendance externe au lancement.
    artifact, metrics = load_artifacts()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(artifact, metrics))
    url = f"http://127.0.0.1:{args.port}"
    print(f"SmartStudent : {url} (Ctrl+C pour arrêter)", flush=True)
    if args.open_browser:
        opener = Timer(.25, webbrowser.open, args=(url,))
        opener.daemon = True
        opener.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
