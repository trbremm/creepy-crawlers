"""Loopback console for continuous Chronos BOLT play."""
import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import secrets
from threading import Event,Lock,Thread
from . import bolt_trial as trial
from .chronos import ROOT


def scan():
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    return [t for t in scanner.find_toys(toy_types=(BOLT,)) if isinstance(t,BOLT)]


class Session:
    def __init__(self):
        self.lock=Lock()
        self.stop=Event()
        self.busy=False
        self.devices={}
        self.level=255
        self.status='Ready'
        self.mode=''
        self.rows=[]
        self.file=None

    def snapshot(self):
        with self.lock:
            return dict(busy=self.busy,status=self.status,mode=self.mode,rows=self.rows[:],level=self.level,
                        file=self.file,devices={k:f'{v.name} / {v.address}' for k,v in self.devices.items()})

    def add(self,row):
        with self.lock:
            self.rows.append(row)
            del self.rows[:-600]
            self.status='Running'

    def start(self,action):
        with self.lock:
            if action.startswith('level='):
                self.level=trial.hardware.roll_limit(int(action[6:]))
                return
            if action=='stop':
                if self.busy:
                    self.stop.set()
                    self.status='Stopping'
                return
            if self.busy:
                raise ValueError('Another operation is in progress.')
            if action not in ('scan','rolling','still') and action not in self.devices:
                raise ValueError('Scan again and select your BOLT.')
            self.stop.clear()
            self.busy=True
            self.rows=[]
            self.file=None
            self.mode='BOLT' if action in self.devices else action
            self.status='Scanning' if action=='scan' else 'Preparing'
            Thread(target=self.work,args=(action,),daemon=True).start()

    def work(self,action):
        status='Complete'
        try:
            if action=='scan':
                devices={secrets.token_hex(12):t for t in scan()}
                with self.lock:
                    self.devices=devices
                status='Select your BOLT' if devices else 'No BOLT found. Wake it and scan again.'
            elif action in ('rolling','still'):
                for row in trial.demo(float(action=='rolling')):
                    if self.stop.wait(.1):
                        break
                    self.add(dict(row,t=row['frame']/10))
            else:
                if not self.stop.is_set():
                    with self.lock:
                        self.status='Connecting'
                        toy=self.devices[action]
                    result=trial.run_selected(toy,self.stop,self.add,lambda:self.level)
                    if result:
                        with self.lock:
                            self.file=result['recording']
                        if not result['stopped']:
                            raise RuntimeError('Final stop was not recorded. Check the ball.')
            if self.stop.is_set():
                status='Stopped'
        except InterruptedError:
            status='Stopped' if self.stop.is_set() else 'Connection interrupted'
        except Exception as exc:
            status=f'{type(exc).__name__} / {str(exc)[:180]}'
        finally:
            with self.lock:
                self.status=status
                self.busy=False


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def reply(self,code,content,kind='application/json'):
        if not isinstance(content,bytes):
            content=json.dumps(content,allow_nan=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(content)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(content)

    def valid(self):
        return self.headers.get('Host')==self.server.host

    def do_GET(self):
        if not self.valid():
            return self.reply(403,{})
        if self.path=='/state':
            return self.reply(200,self.server.session.snapshot())
        if self.path=='/':
            page=(ROOT/'sphero/chronos.html').read_bytes()
            return self.reply(200,page.replace(b'__TOKEN__',self.server.token.encode()),'text/html')
        assets={f'/style/{file}':ROOT/'docs/style'/file for file in
                ('pyro.css','pyro.js','site.css','site.js','pin.js')}
        assets['/console.js']=ROOT/'sphero/chronos-console.js'
        if self.path not in assets:
            return self.reply(404,{})
        return self.reply(200,assets[self.path].read_bytes(),
                          'text/css' if self.path.endswith('.css') else 'text/javascript')

    def do_POST(self):
        if (not self.valid() or self.path!='/action' or
                self.headers.get('Origin')!='http://'+self.server.host or
                self.headers.get('X-Chronos')!=self.server.token):
            return self.reply(403,{})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<80:
                raise ValueError('Bad request')
            self.server.session.start(self.rfile.read(length).decode('ascii'))
        except ValueError as exc:
            return self.reply(409,dict(error=str(exc)))
        self.reply(200,self.server.session.snapshot())


def serve(port=8735):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.host=f'127.0.0.1:{server.server_port}'
    server.session=Session()
    server.token=secrets.token_hex(24)
    return server


if __name__=='__main__':
    with serve() as server:
        print('http://'+server.host+'/',flush=True)
        server.serve_forever()
