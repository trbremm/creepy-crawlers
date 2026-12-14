"""Loopback-only, read-only browser interface."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import webbrowser

from .catalog import ROOT, reply

ASSETS = {
    "/bolt": ("pandora/bolt.html", "text/html"),
    "/bolt.js": ("pandora/bolt.js", "text/javascript"),
    "/brain.mjs": ("pandora/brain.mjs", "text/javascript"),
    "/pin.js": ("docs/style/pin.js", "text/javascript"),
    "/": ("pandora/index.html", "text/html"),
    "/app.js": ("pandora/app.js", "text/javascript"),
    "/pyro.css": ("docs/style/pyro.css", "text/css"),
    "/pyro.js": ("docs/style/pyro.js", "text/javascript"),
}


class Handler(BaseHTTPRequestHandler):
    def send(self, content, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.send_error(403)
        if self.path == "/engine.mjs":
            # Share the exact stepper without the Node imports or CLI.
            source = (ROOT/"volumes/engine.mjs").read_text(encoding="utf-8")
            return self.send(source[source.index("const ops ="):source.index("if (process.argv")].encode(), "text/javascript")
        if self.path == "/bolt/trace":
            from .bolt import snapshot
            try:
                body = json.dumps(snapshot(self.server.trace), allow_nan=False)
            except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError):
                body = '{"status":"invalid","frames":[]}'
            return self.send(body.encode(), "application/json")
        if self.path not in ASSETS:
            return self.send_error(404)
        path, mime = ASSETS[self.path]
        self.send((ROOT / path).read_bytes(), mime)

    def do_POST(self):
        if (self.path not in ("/chat","/bolt/build") or self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != "http://" + self.server.host
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length <= 32768:
                return self.send_error(413)
            data = json.loads(self.rfile.read(length))
            if self.path == "/bolt/build":
                from .bolt import compile_goal
                return self.send(json.dumps(compile_goal(data)).encode(), "application/json")
            message, previous = data["message"], data.get("previous", [])
            if (not isinstance(message, str) or not 0 < len(message) <= 4000
                    or not isinstance(previous, list) or len(previous) > 8
                    or any(not isinstance(n, str) or n not in self.server.entries for n in previous)):
                return self.send_error(400)
        except (KeyError, TypeError, ValueError, RecursionError):
            return self.send_error(400)
        try:
            answer, choices = reply(self.server.entries, message, previous)
        except (ValueError, OSError) as exc:
            answer, choices = str(exc), []
        body = json.dumps(dict(answer=answer, choices=choices, size=len(self.server.entries)))
        self.send(body.encode(), "application/json")


def build_server(entries, port=0, trace=None):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.host = f"127.0.0.1:{server.server_port}"
    server.entries = entries
    server.trace = Path(trace).resolve() if trace else None
    return server


def serve(entries, port, no_browser, trace=None):
    if not 0 <= port <= 65535:
        raise ValueError("Port must be between 0 and 65535.")
    with build_server(entries, port, trace) as server:
        url = "http://" + server.host + ("/bolt" if trace else "")
        print(f"Pandora · {url} · Ctrl+C to stop", flush=True)
        if not no_browser:
            webbrowser.open(url)
        server.serve_forever()
