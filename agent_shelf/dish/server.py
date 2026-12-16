"""Loopback only. No model hub or cloud inference at runtime."""
import argparse
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                  HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
from ring import HOME, Ring
import words

ASSETS = {"/": (HOME / "index.html", "text/html"),
          "/app.js": (HOME / "app.js", "text/javascript"),
          "/pyro.js": (HOME.parents[1] / "docs/style/pyro.js", "text/javascript")}
ring_lock = threading.Lock()
text_lock = threading.Lock()
ring = None


class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime="application/json", status=200):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != address or self.path not in ASSETS:
            return self.send({}, status=404)
        path, mime = ASSETS[self.path]
        self.send(path.read_bytes(), mime)

    def do_POST(self):
        global ring
        if (self.headers.get("Host") != address or self.headers.get("Origin") != url or
                self.headers.get("Content-Type") != "application/json"):
            return self.send({}, status=403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 32768:
                raise ValueError("Request too large")
            data = json.loads(self.rfile.read(size))
            if self.path == "/stop":
                self.send({})
                threading.Thread(target=self.server.shutdown).start()
                return
            if self.path == "/text":
                with text_lock:
                    result = words.run(**data)
            elif self.path in ("/reset", "/step"):
                with ring_lock:
                    if self.path == "/reset":
                        if ring is None:
                            ring = Ring(args.cpu)
                        result = ring.reset(**data)
                    else:
                        if ring is None or data.pop("tick") != ring.tick:
                            raise ValueError("Reset this shared dish before continuing.")
                        result = ring.step(**data)
            else:
                return self.send({}, status=404)
        except Exception as exc:
            return self.send(dict(error=str(exc)), status=400)
        self.send(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--open", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    address = f"127.0.0.1:{args.port}"
    url = "http://" + address
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(url, flush=True)
        if args.open:
            webbrowser.open(url)
        server.serve_forever()
