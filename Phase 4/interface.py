"""Interface locale pour pipeline.py, sans dépendance web."""
import csv
import json
import secrets
import subprocess
import sys
import tempfile
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
PREFIX = "/" + secrets.token_urlsafe(24) + "/"
files = {}


def result(folder):
    with (folder / "simulation.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    if not rows or rows[0]["statut"] != "ok":
        raise ValueError(rows[0]["erreur"] if rows else "CSV vide")
    name = Path(rows[0]["cdf"]).name
    data = {"rows": rows, "folder": str(folder)}
    for key in ("spectrogrammes", "annotations", "csv"):
        path = folder / "simulation.csv" if key == "csv" else folder / key / Path(name).with_suffix(".png")
        if not path.is_file():
            raise ValueError("Résultat incomplet")
        link = secrets.token_hex(12) + path.suffix
        files[link] = path
        data[key] = link
    return data


class App(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, mime="application/json", status=200):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.path.startswith(PREFIX):
            return self.send_error(404)
        key = self.path[len(PREFIX):]
        if not key:
            return self.reply((ROOT / "interface.html").read_bytes(), "text/html; charset=utf-8")
        if key == "essai":
            try:
                return self.reply(result(ROOT / "essai"))
            except (OSError, ValueError, KeyError):
                return self.reply(None)
        if key in files and files[key].is_file():
            return self.reply(files[key].read_bytes(), "text/csv" if key.endswith(".csv") else "image/png")
        self.send_error(404)

    def do_POST(self):
        if self.path != PREFIX + "analyse" or self.headers.get("Origin") != self.server.origin:
            return self.send_error(403)
        try:
            name = Path(unquote(self.headers.get("X-Name", ""))).name
            if not name.lower().endswith(".cdf") or name.startswith((".", "=", "+", "-", "@")) or not name.isprintable():
                raise ValueError("Nom de fichier CDF invalide")
            left = int(self.headers.get("Content-Length", 0))
            if not 0 < left <= 1024**3:
                raise ValueError("Fichier vide ou supérieur à 1 Gio")
            dest = ROOT / "resultats" / (datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(4))
            with tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / name
                with source.open("wb") as stream:
                    while left:
                        block = self.rfile.read(min(left, 1024**2))
                        if not block:
                            raise ValueError("Transfert interrompu")
                        stream.write(block)
                        left -= len(block)
                proc = subprocess.run([sys.executable, str(ROOT / "pipeline.py"), str(source),
                                       str(dest), "--simulation"], capture_output=True, text=True)
                if proc.returncode and not (dest / "simulation.csv").exists():
                    raise ValueError(proc.stderr.strip().splitlines()[-1] if proc.stderr else "Échec de la conversion")
                data = result(dest)
        except (ValueError, OSError, KeyError) as exc:
            return self.reply({"error": str(exc)}, status=400)
        self.reply(data)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), App) as server:
        server.origin = "http://127.0.0.1:" + str(server.server_port)
        print(server.origin + PREFIX, flush=True)
        webbrowser.open(server.origin + PREFIX)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
