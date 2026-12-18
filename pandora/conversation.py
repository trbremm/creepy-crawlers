"""Loopback or paired LAN text and voice console. No command execution or microphone on the server."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
import secrets
import time
from pathlib import Path
import socket
import ssl
import threading
import webbrowser

from . import speech

ASSETS = {"/": ("index.html", "text/html"), "/page.css": ("page.css", "text/css"),
          "/page.js": ("page.js", "text/javascript"), "/mic.js": ("mic.js", "text/javascript"),
          "/moth.svg": ("moth.svg", "image/svg+xml")}


def recognize(pcm, mode):
    if mode == "taught":
        from .local_ear import location
        from .ear import features, match
        path = location()
        if not path.exists():
            return ""
        return match(json.loads(path.read_bytes()), features(pcm)) or ""
    return speech.bridge("pcm", pcm=base64.b64encode(pcm).decode(),
                         phrases=speech.PROMPTS if mode == "guided" else [])["text"]


class Page(BaseHTTPRequestHandler):
    def handle(self):
        try:
            super().handle()
        except (ssl.SSLError, ConnectionError):
            # A browser can decline the self-signed certificate before sending HTTP.
            pass

    def log_message(self, *args):
        pass

    def send(self, data, mime="application/json", status=200):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; media-src blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header("Permissions-Policy", "microphone=(self), camera=()")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.send({}, status=403)
        if self.path == "/" and self.server.pairing_info:
            return self.send(self.server.pairing_info, "text/plain")
        if self.path not in ASSETS:
            return self.send({}, status=404)
        name, mime = ASSETS[self.path]
        self.send((Path(__file__).with_name("conversation_ui")/name).read_bytes(), mime)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.host or
                self.headers.get("Origin") != self.server.origin or
                self.headers.get_content_type() != "application/json"):
            return self.send({}, status=403)
        if self.server.pairing_info:
            return self.send({}, status=403)
        if self.server.network and self.path != "/pair":
            if (not secrets.compare_digest(self.headers.get("Authorization", "").encode(),
                                           self.server.auth) or self.path not in ("/ask", "/say", "/hear")):
                return self.send(dict(error="Reload to pair again."), status=403)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 540000:
                raise ValueError
            job = json.loads(self.rfile.read(n))
            if not isinstance(job, dict):
                raise ValueError
            if self.server.network and self.path == "/pair":
                with self.server.attempt:
                    now = time.monotonic()
                    if now < self.server.retry:
                        return self.send(dict(error="Wait two seconds before retrying."), status=429)
                    if not secrets.compare_digest(str(job.get("code")).encode(), self.server.code):
                        self.server.retry = now + 2
                        return self.send(dict(error="Check the code on the PC."), status=403)
                    return self.send(dict(auth=self.server.auth.decode()))
            if self.server.network and job.get("mode") == "taught":
                return self.send(dict(error="Taught phrases are available on the PC only."), status=403)
            text = job.get("text", "")
            if not isinstance(text,str) or len(text)>2000:
                raise ValueError
            if self.path == "/ask" and text.strip():
                prior = job.get("prior", [])
                if not isinstance(prior,list) or len(prior)>100 or not all(
                        isinstance(k,str) and k in self.server.entries for k in prior):
                    raise ValueError
                try:
                    answer, choices, spoken = speech.turn(self.server.entries, text, prior, practice=False)
                except ValueError as exc:
                    return self.send(dict(answer=str(exc),choices=[],spoken=str(exc)))
                return self.send(dict(answer=answer,choices=choices,spoken=spoken))
            if not self.server.busy.acquire(blocking=False):
                return self.send(dict(error="Voice is busy. Try again shortly."), status=429)
            try:
                if self.path == "/hear" and job.get("mode") in ("guided","dictate","taught"):
                    pcm = base64.b64decode(job["pcm"], validate=True)
                    if not 3200 <= len(pcm) <= 384000 or len(pcm)%2:
                        raise ValueError
                    return self.send(dict(text=recognize(pcm,job["mode"])))
                if self.path == "/say" and 0 < len(text) <= 400:
                    voice = job.get("voice")
                    if voice not in (None,"Microsoft Zira Desktop","Microsoft David Desktop"):
                        raise ValueError
                    wav = speech.bridge("wave", voice=voice, text=text)["wave"]
                    return self.send(base64.b64decode(wav), "audio/wav")
            finally:
                self.server.busy.release()
            raise ValueError
        except (ValueError,TypeError,KeyError,RecursionError):
            return self.send(dict(error="Check the message or recording."), status=400)
        except (RuntimeError,OSError):
            return self.send(dict(error="Voice unavailable. Check your Windows speech settings or type instead."), status=503)


class Console(ThreadingHTTPServer):
    network = None
    pairing_info = None

    def verify_request(self, request, client_address):
        request.settimeout(20)
        return self.network is None or ipaddress.ip_address(client_address[0]) in self.network

    # Windows otherwise allows a second server to share a busy address.
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def build(entries, port=0, lan=None):
    address = "127.0.0.1"
    if lan:
        from .server import lan_tls
        interface = ipaddress.IPv4Interface(lan)
        if not any(interface.network.subnet_of(ipaddress.IPv4Network(block))
                   for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
            raise ValueError("Choose a private LAN address with subnet prefix.")
        address = str(interface.ip)
        context, fingerprint = lan_tls(address)
    server = Console((address, port), Page)
    server.host = f"{address}:{server.server_port}"
    server.origin = ("https://" if lan else "http://") + server.host
    if lan:
        server.network = interface.network
        server.fingerprint = fingerprint
        server.code = f"{secrets.randbelow(10**8):08d}".encode()
        server.auth = ("Bearer " + secrets.token_urlsafe(32)).encode()
        server.attempt = threading.Lock()
        server.retry = 0
        server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    server.entries = entries
    server.busy = threading.Lock()
    return server


def serve(entries, opts):
    from contextlib import ExitStack
    with ExitStack() as stack:
        server = stack.enter_context(build(entries, opts.port, opts.lan))
        url = server.origin + "/"
        if opts.lan:
            local = stack.enter_context(build({}, server.server_port))
            local.pairing_info = (
                f"Pandora on your phone\n\nOpen {url} on the same Wi-Fi.\n"
                f"Pairing code   {server.code.decode()}\n\n"
                f"Check the phone certificate SHA-256 against this PC before pairing.\n"
                f"{server.fingerprint}\n"
                "Only enter the code on the verified page. Restart the server to revoke access."
            ).encode()
            threading.Thread(target=local.serve_forever, daemon=True).start()
            stack.callback(local.shutdown)
            print("Phone", url, flush=True)
            url = local.origin + "/"
        print(url, "  Press Ctrl+C to stop Pandora.",flush=True)
        if not opts.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
