"""Loopback by default. Optional subnet-restricted IPv4 HTTPS viewer."""
import ipaddress
import hashlib
import shutil
import ssl
import tempfile
import threading
import sqlite3
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import webbrowser

from .catalog import ROOT
from . import vocabulary
from . import needs, workbench
from . import knock

ASSETS = {
    "/pair": ("pandora/pair.html", "text/html"),
    "/pair.js": ("pandora/pair.js", "text/javascript"),
    "/sprk": ("pandora/sprk.html", "text/html"),
    "/sprk/roll": ("pandora/yang-first-roll.jsonl", "application/x-ndjson"),
    "/sprk/example": ("pandora/sprk-first.jsonl", "application/x-ndjson"),
    "/sprk.js": ("pandora/sprk.js", "text/javascript"),
    "/deck.css": ("pandora/deck.css", "text/css"),
    "/deck.js": ("pandora/deck.js", "text/javascript"),
    "/remote.js": ("pandora/remote.js", "text/javascript"),
    "/choices": ("pandora/choices.html", "text/html"),
    "/choices.css": ("pandora/choices.css", "text/css"),
    "/choices.mjs": ("pandora/choices.mjs", "text/javascript"),
    "/choices.json": ("pandora/choices.json", "application/json"),
    "/first_want.mjs": ("pandora/first_want.mjs", "text/javascript"),
    "/light": ("pandora/light.html", "text/html"),
    "/light.css": ("pandora/light.css", "text/css"),
    "/light.mjs": ("pandora/light.mjs", "text/javascript"),
    "/light_mind.mjs": ("pandora/light_mind.mjs", "text/javascript"),
    "/light_world.mjs": ("pandora/light_world.mjs", "text/javascript"),
    "/docs/sphero/twin.mjs": ("docs/sphero/twin.mjs", "text/javascript"),
    "/original": ("pandora/knock.html", "text/html"),
    "/original.js": ("pandora/knock.js", "text/javascript"),
    "/original.css": ("pandora/knock.css", "text/css"),
    "/bolt": ("pandora/bolt.html", "text/html"),
    "/bolt.js": ("pandora/bolt.js", "text/javascript"),
    "/brain.mjs": ("pandora/brain.mjs", "text/javascript"),
    "/pin.js": ("docs/style/pin.js", "text/javascript"),
    "/": ("pandora/index.html", "text/html"),
    "/app.js": ("pandora/app.js", "text/javascript"),
    "/workbench.css": ("pandora/workbench.css", "text/css"),
    "/workbench.js": ("pandora/workbench.js", "text/javascript"),
    "/pyro.css": ("docs/style/pyro.css", "text/css"),
    "/pyro.js": ("docs/style/pyro.js", "text/javascript"),
}


def discovery(network):
    """Keep local prompts and review text out of the passwordless viewer."""
    with needs.database() as db:
        row = db.execute("SELECT seq,data FROM events WHERE kind='T1 proposal' ORDER BY seq DESC LIMIT 1").fetchone()
        if not row:
            return None
        summary = json.loads(row["data"])["summary"]
        released = db.execute("SELECT 1 FROM events WHERE kind='T1 release' AND seq>?", (row["seq"],)).fetchone()
        keys = ["gene", "reader_passed", "field_effect", "proposal", "simulation", "changed"]
        if not network:
            keys.extend(["gap", "review", "hypothesis"])
        trials = [{key: r[key] for key in ("id","peak_mm","last_mm","units","distance_mm_over_time","flags")}
                  for r in summary["observations"]]
        data = dict({k:summary[k] for k in keys}, trials=trials, released=bool(released))
        if "policy" in summary:
            from .t1 import compile_reader
            from .t1_policy import compile_policy
            data["board"] = dict(reader=compile_reader(summary["gene"]),
                                 policy=compile_policy(summary["policy"]))
            data["generations"] = [step["gene"] for step in summary["rounds"]]
        return data


class Handler(BaseHTTPRequestHandler):
    def authorized(self):
        if self.headers.get("Host") != self.server.host:
            self.send_error(403)
            return False
        if self.server.network is None:
            return True
        if ipaddress.ip_address(self.client_address[0]) not in self.server.network:
            self.send_error(403)
            return False
        return True

    def send(self, content, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if not self.authorized():
            return
        if self.path=="/pair/state":
            remote=getattr(self.server,"remote",None)
            return self.send(json.dumps(remote.pair.snapshot() if remote else None).encode(),"application/json")
        if self.path=="/t1":
            remote=getattr(self.server,"remote",None)
            return self.send(json.dumps(remote.snapshot() if remote else None).encode(),"application/json")
        if self.path=="/t1/example" and getattr(self.server,"remote",None):
            from .bolt_catalogue import example
            try:return self.send(json.dumps(example(),allow_nan=False).encode(),"application/json")
            except (OSError,ValueError,KeyError):return self.send_error(404)
        if self.path == "/light/evidence":
            from .light_view import snapshot
            return self.send(json.dumps(snapshot(private=self.server.network is None),allow_nan=False).encode(),"application/json")
        if self.path.startswith("/original/"):
            key = self.path[len("/original/"):]
            try:
                if key == "brain.js":
                    knock.knock.verify()
                    source = b"\n;\n".join((knock.knock.FROZEN/p).read_bytes() for p in knock.knock.MANIFEST["scripts"])
                    return self.send(source,"text/javascript")
                data = knock.sessions() if key == "runs" else knock.view(key)
                return self.send(json.dumps(data,allow_nan=False).encode(),"application/json")
            except (OSError,ValueError,KeyError):
                return self.send_error(404)
        if self.server.network and self.path in ("/needs", "/bolt/trace"):
            return self.send_error(403)
        if self.path == "/anatomy":
            from .anatomy import records
            return self.send(json.dumps(records(self.server.entries)).encode(),"application/json")
        if self.path == "/needs":
            return self.backlog({})
        if self.path == "/workbench" or self.path.startswith("/recording/"):
            try:
                if self.path == "/workbench":
                    data = workbench.overview(len(self.server.entries))
                    data["discovery"] = discovery(self.server.network)
                    if self.server.network:
                        for item in data["sessions"]:
                            item.pop("need",None)
                            item.pop("next",None)
                else:
                    from .bolt import snapshot
                    key = int(self.path.removeprefix("/recording/"))
                    path, _, raw = workbench.recording(key)
                    data = snapshot(path, saved=raw)
                    if self.server.network and data.get("body"):
                        data["body"].pop("need",None)
                return self.send(json.dumps(data,allow_nan=False).encode(),"application/json")
            except (ValueError,TypeError,KeyError,OSError,IndexError,sqlite3.Error):
                return self.send_error(404)
        if self.path in ("/engine.mjs", "/volumes/engine.mjs"):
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

    def backlog(self,data):
        try:
            with needs.database() as db:
                action = data.get("action")
                key = data.get("id")
                if data and (type(key) is not int or action not in ("show","review","defer")):
                    return self.send_error(400)
                if action == "review":
                    needs.review(db,self.server.entries,key)
                if action == "defer":
                    needs.defer(db,key)
                result = needs.report(db,key if action == "show" else None)
        except (ValueError,TypeError,OSError,RuntimeError,sqlite3.Error,subprocess.SubprocessError) as exc:
            result = {"error":str(exc)}
        self.send(json.dumps(result).encode(),"application/json")

    def do_POST(self):
        if not self.authorized():
            return
        if self.server.network and self.path not in ("/bolt/build", "/battery","/pair/state","/t1"):
            return self.send_error(403)
        if (self.path not in ("/chat","/bolt/build","/needs","/battery","/pair/state","/t1","/sprk")
                or self.headers.get("Origin") != self.server.scheme + self.server.host
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length <= 32768:
                return self.send_error(413)
            data = json.loads(self.rfile.read(length))
            if self.path == "/sprk":
                from .sprk import respond
                return respond(self, data)
            if self.path=="/pair/state":
                remote=getattr(self.server,"remote",None)
                if not remote:return self.send_error(403)
                try:
                    state=remote.pair.request(data)
                    if data.get("op")=="stop" and data.get("target","both")!="yang":
                        remote.request({"op":"stop"})
                except RuntimeError:return self.send_error(409)
                return self.send(json.dumps(state).encode(),"application/json")
            if self.path=="/t1":
                if not getattr(self.server,"remote",None):return self.send_error(403)
                try:
                    state=self.server.remote.request(data)
                    if data.get("op")=="stop":
                        self.server.remote.pair.request(dict(op="stop",target="yin"))
                except RuntimeError:return self.send_error(409)
                return self.send(json.dumps(state).encode(),"application/json")
            if self.path=="/battery":
                if not isinstance(data,dict) or set(data)!={"id"} or type(data["id"]) is not int:
                    return self.send_error(400)
                try:
                    power=workbench.battery(data["id"])
                except (OSError,ValueError,RuntimeError,KeyError,sqlite3.Error,subprocess.SubprocessError):
                    return self.send_error(503)
                return self.send(json.dumps(power,allow_nan=False).encode(),"application/json")
            if self.path == "/needs" and isinstance(data,dict):
                return self.backlog(data)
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
            answer, choices = vocabulary.respond(self.server.entries, message, previous, source="web")
        except (ValueError, OSError) as exc:
            answer, choices = str(exc), []
        key = needs.observe_search(message,answer)
        payload = dict(answer=answer,choices=choices,size=len(self.server.entries),need=key)
        if message.strip()=="/words pending" and answer.startswith("#"):
            try:
                rows = vocabulary.Shelf().entries("pandora")
                payload["proposals"] = [dict(id=r["id"],phrase=r["phrase"],meaning=r["meaning"],
                                              source=r["source"]) for r in rows if not r["approved"]]
                if payload["proposals"]:
                    payload["answer"] = "Review these proposals before Pandora uses them."
            except (OSError, sqlite3.Error):
                pass
        body = json.dumps(payload)
        self.send(body.encode(), "application/json")


def lan_tls(address):
    openssl = shutil.which("openssl") or r"C:\Program Files\Git\usr\bin\openssl.exe"
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    with tempfile.TemporaryDirectory() as folder:
        key, cert = Path(folder)/"key.pem", Path(folder)/"cert.pem"
        subprocess.run([openssl,"req","-x509","-newkey","ec","-pkeyopt","ec_paramgen_curve:prime256v1",
                        "-nodes","-days","1","-subj","/CN=Pandora",
                        "-addext","subjectAltName=IP:"+address,"-keyout",str(key),"-out",str(cert)],
                       check=True,timeout=15,capture_output=True)
        context.load_cert_chain(cert,key)
        fingerprint=hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.read_text())).hexdigest()
    return context,fingerprint


def build_server(entries, port=0, trace=None, *, lan=None):
    address = "127.0.0.1"
    network = None
    if lan:
        interface = ipaddress.IPv4Interface(lan)
        network = interface.network
        if not any(network.subnet_of(ipaddress.IPv4Network(block))
                   for block in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")):
            raise ValueError("Choose a private LAN address with its subnet prefix")
        address = str(interface.ip)
        context,fingerprint=lan_tls(address)
    server = ThreadingHTTPServer((address, port), Handler)
    server.network = network
    server.scheme = "https://" if network else "http://"
    if network:
        server.socket=context.wrap_socket(server.socket,server_side=True,do_handshake_on_connect=False)
        server.fingerprint=fingerprint
    server.host = f"{address}:{server.server_port}"
    server.entries = entries
    server.trace = Path(trace).resolve() if trace else None
    return server


def serve(entries, port, no_browser, trace=None, lan=None, t1_control=False):
    if not 0 <= port <= 65535:
        raise ValueError("Port must be between 0 and 65535.")
    with build_server(entries, port, trace, lan=lan) as server:
        if lan:
            print(f"HTTPS viewer open to everyone on {server.network}", flush=True)
            print(f"SHA256 {server.fingerprint}",flush=True)
        url = server.scheme + server.host + ("/bolt" if trace else "")
        if t1_control:
            from .remote import Remote
            server.remote=Remote()
        print(f"Pandora Â· {url} Â· Ctrl+C to stop", flush=True)
        if not no_browser:
            webbrowser.open(url)
        if lan and t1_control:
            with build_server(entries,server.server_port,trace) as local:
                local.remote=server.remote
                threading.Thread(target=local.serve_forever,daemon=True).start()
                try:
                    server.serve_forever()
                finally:
                    server.remote.pair.request(dict(op='stop'))
                    server.remote.request(dict(op='stop'))
                    local.shutdown()
        else:
            server.serve_forever()
