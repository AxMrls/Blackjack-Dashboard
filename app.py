"""Launch a local, dependency-free dashboard."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from engine import analyze

ROOT = Path(__file__).resolve().parent

class Handler(BaseHTTPRequestHandler):
    def send(self, status, data, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self.send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/analyze":
            self.send(404, b"Not found", "text/plain")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError("Solicitud inválida.")
            payload = json.loads(self.rfile.read(length))
            result = analyze(payload)
            self.send(200, json.dumps(result).encode(), "application/json")
        except (ValueError, TypeError) as e:
            self.send(400, json.dumps({"error": str(e)}).encode(), "application/json")
        except Exception:
            self.send(500, b'{"error":"Error interno de simulacion."}', "application/json")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8501)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Dashboard: http://127.0.0.1:{args.port}  |  Ctrl+C para cerrar")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
