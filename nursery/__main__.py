"""Run from the repository root with python -m nursery."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import webbrowser

from . import store, life

ROOT = Path(__file__).resolve().parent
STYLES = {"/style/"+f:ROOT.parent/"docs"/"style"/f
          for f in ("site.js","pin.js","pyro.js","pyro.css","site.css")}


def server(home, port=0):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def send(self,data,code=200,mime="application/json"):
            if not isinstance(data,bytes):
                data = store.encode(data).encode()
            self.send_response(code)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Frame-Options","DENY")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.headers.get("Host")!=self.server.host:
                return self.send({},403)
            if self.path=="/organs":
                return self.send(store.registry(home))
            if self.path=="/state":
                return self.send(store.view(home))
            if self.path=="/":
                return self.send((ROOT/"index.html").read_bytes(),mime="text/html")
            if self.path in STYLES:
                return self.send(STYLES[self.path].read_bytes(),
                                 mime="text/css" if self.path.endswith(".css") else "text/javascript")
            self.send({},404)

        def do_POST(self):
            if (self.path!="/step" or self.headers.get("Host")!=self.server.host or
                    self.headers.get("Origin")!="http://"+self.server.host or
                    self.headers.get_content_type()!="application/json"):
                return self.send({},403)
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0<size<=1024:
                    raise ValueError("Invalid request size")
                opts = json.loads(self.rfile.read(size))
                cmd = opts.pop("cmd")
                if any(type(v) is not bool or k not in ("shade","blocked","delay","passive","missing")
                       for k,v in opts.items() if k!="slope"):
                    raise ValueError("Unknown intervention")
                store.step(home,cmd,opts)
                self.send(store.view(home))
            except (TypeError,KeyError,AttributeError,ValueError) as error:
                self.send(dict(error=str(error)),400)

    httpd = HTTPServer(("127.0.0.1",port), Handler)
    httpd.host = f"127.0.0.1:{httpd.server_port}"
    return httpd


def run(args):
    h,cmd = args.home,args.cmd
    if cmd=="create":
        return store.create(h,args.rng,seed=args.seed)
    if cmd=="wake":
        if not h.exists():
            store.create(h,args.rng,seed=args.seed)
        store.view(h)
        with server(h,args.port) as httpd:
            url = "http://"+httpd.host+"/"
            print(f"{h.resolve()}\n{url}   Ctrl+C to sleep",flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                pass
        return store.replay(h) if args.verify else "Asleep. Completed steps saved."
    if cmd=="simulate":
        if not 1<=args.steps<=10000:
            raise ValueError("Choose 1 to 10000 steps")
        for _ in range(args.steps):
            row = store.step(h,opt=dict(slope=args.slope,passive=args.passive,delay=args.delay))
        return row
    if cmd=="replay":
        return store.replay(h)
    if cmd=="observe":
        if not args.address:
            raise ValueError("Exact SB- address required")
        return store.episode(h,address=args.address)
    if cmd in ("import","recover","compare","export","inherit","offer","question") and not args.file:
        raise ValueError("Supply the file or second home")
    if cmd=="import":
        return store.episode(h,path=args.file)
    if cmd=="recover":
        if not args.target:
            raise ValueError("Supply a new target directory")
        return store.recover(h,args.file,args.target)
    if cmd=="compare":
        return store.compare(h,args.file)
    if cmd=="registry":
        return store.registry(h)
    if cmd=="offer":
        if args.file.stat().st_size>4096:
            raise ValueError("Packet too large")
        packet = json.loads(args.file.read_text(encoding="utf-8-sig"))
        life.compile_organ(packet)
        return store.step(h,"shadow",packet=packet)
    if cmd in ("activate","retire","restore","shadow","checkpoint"):
        return store.step(h,cmd)
    with store.session(h) as (db,s):
        if cmd=="history":
            return list(store.events(db,-1))
        if cmd=="inspect":
            return s
        if cmd=="inherit":
            return store.create(args.file,s["rng"],parent=dict(id=s["id"],age=s["age"],material="seed"))
        if cmd=="export":
            if s["active"]=="pooled":
                raise ValueError("Activate a signed organ first")
            packet = dict(contract=life.LAG if s["active"]=="lag" else life.PORT,origin=f'{s["id"]}/g{s["generation"]}/t{s["age"]}',
                          memory=s["memory"])
        if cmd=="question":
            rows = store.frames(db,64)
            for row in rows:
                for key in ("raw","x"):
                    del row[key]
            packet = dict(version=1,frames=rows,active=s["active"],memory=s["memory"],
                          shadow=s["shadow"],shelf=["pooled","signed","lag"],contracts=[life.PORT,life.LAG],
                          proposal=dict(contract=life.PORT,memory=None,origin="manual"))
        with args.file.open("x",encoding="utf8") as output:
            json.dump(packet,output,indent=2)
        return str(args.file)


def main():
    parser = argparse.ArgumentParser(description="FrankenBOLT · local nursery, physical drive disabled")
    parser.add_argument("cmd",choices=("create wake simulate inspect history replay observe import "
                        "checkpoint recover compare inherit registry question export offer shadow "
                        "activate retire restore").split(),nargs="?",default="wake")
    parser.add_argument("home",type=Path,nargs="?",default=Path.home()/"FrankenBOLT"/"first")
    parser.add_argument("file",type=Path,nargs="?")
    parser.add_argument("target",type=Path,nargs="?")
    parser.add_argument("--seed",type=Path)
    parser.add_argument("--rng",type=int,default=17)
    parser.add_argument("--steps",type=int,default=16)
    parser.add_argument("--slope",type=int,choices=(-1,0,1),default=1)
    parser.add_argument("--address")
    parser.add_argument("--port",type=int,default=0)
    for flag in ("passive","delay","no-browser","verify"):
        parser.add_argument("--"+flag,action="store_true")
    try:
        print(json.dumps(run(parser.parse_args()),indent=2))
    except (ValueError,RuntimeError,OSError,TypeError,store.sqlite3.Error) as error:
        parser.error(str(error))


if __name__=="__main__":
    main()
