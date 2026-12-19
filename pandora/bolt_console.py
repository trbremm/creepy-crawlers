"""One local dashboard, two independent Chronos controllers."""
import asyncio
from concurrent.futures import CancelledError
import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import secrets
import time
from threading import Event,Lock,Thread
from . import bolt_trial as trial
from . import chronos_phone as phone
from .chronos import ROOT


class Connection:
    """Own one Bleak event loop per toy, including service discovery."""
    def __init__(self,device):
        from bleak import BleakClient
        self.loop=asyncio.new_event_loop()
        self.thread=Thread(target=self.loop.run_forever,daemon=True)
        self.client=BleakClient(device,timeout=90.,winrt={'use_cached_services':False})
        self.thread.start()
        try:
            self.execute(self.client.connect(),timeout=100)
        except BaseException:
            self.close()
            raise

    def execute(self,operation,timeout=10):
        future=asyncio.run_coroutine_threadsafe(operation,self.loop)
        try:
            return future.result(timeout)
        except CancelledError as exc:
            raise ConnectionError('Windows canceled Bluetooth operation') from exc
        except TimeoutError:
            future.cancel()
            raise

    def set_callback(self,uuid,callback):
        self.execute(self.client.start_notify(uuid,callback))

    def write(self,uuid,data):
        self.execute(self.client.write_gatt_char(uuid,data,response=True))

    def close(self):
        try:
            if self.client.is_connected:
                self.execute(self.client.disconnect(),timeout=5)
        finally:
            self.loop.call_soon_threadsafe(self.loop.stop)
            self.thread.join(2)
            if not self.thread.is_alive():
                self.loop.close()


def scan():
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    from spherov2.toy.sprk2 import Sprk2
    from spherov2.adapter.bleak_adapter import BleakAdapter
    # Pass discovered BLEDevice objects through to Bleak. Address-only
    # connects would each trigger a second, competing Windows scan.
    found={}
    class Adapter(Connection):
        @staticmethod
        def scan_toys(timeout):
            devices=BleakAdapter.scan_toys(timeout)
            found.update((d.address,d) for d in devices)
            return devices
        def __init__(self,address):
            super().__init__(found[address])
    toys=scanner.find_toys(toy_types=(BOLT,Sprk2),adapter=Adapter,timeout=7)
    return {key:[t for t in toys if isinstance(t,cls)]
            for key,cls in [('yin',BOLT),('yang',Sprk2)]}


_scan_lock=Lock()


class Session:
    def __init__(self,gland=False,chorus=False):
        self.gland=gland or chorus
        self.chorus=chorus
        import os
        self.cord=bool(os.environ.get('COMPASS_TIDE'))
        if self.cord:
            self.chorus=self.gland=True
        self.lock=Lock()
        self.stop=Event()
        self.busy=False
        self.devices={}
        self.level=255
        self.status='Ready'
        self.updated=0.
        self.mode=''
        self.rows=[]
        self.sequence=0
        self.file=None
        self.partner=None

    def signal(self):
        with self.lock:
            if self.busy and self.status=='Running' and self.rows and time.monotonic()-self.updated<1:
                lamp=self.rows[-1].get('lamp',{})
                if not lamp.get('error') and lamp.get('applied'):
                    return lamp['applied']['rgb'][:]

    def snapshot(self):
        with self.lock:
            status=self.status
            if status=='Running' and time.monotonic()-self.updated>2:
                status='Waiting for telemetry'
            brain='cord' if self.cord else 'chorus' if self.chorus else 'gland' if self.gland else 'original'
            return dict(busy=self.busy,status=status,mode=self.mode,rows=self.rows[:],level=self.level,brain=brain,
                        sequence=self.sequence,file=self.file,devices={k:f'{v.name} / {v.address}' for k,v in self.devices.items()})

    def add(self,row):
        with self.lock:
            self.sequence+=1
            self.rows.append(dict(row,received=time.monotonic()))
            del self.rows[:-600]
            self.updated=time.monotonic()
            if not self.stop.is_set():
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
            if action in ('brain=original','brain=gland','brain=chorus','brain=cord'):
                self.cord=action=='brain=cord'
                self.chorus=self.cord or action=='brain=chorus'
                self.gland=action!='brain=original'
                self.rows=[]
                self.file=None
                self.status='Ready' if self.devices else 'Scan for device'
                return
            if action not in self.devices:
                raise ValueError('Scan again and select the ball.')
            self.stop.clear()
            self.busy=True
            self.rows=[]
            self.file=None
            self.mode=type(self.devices[action]).__name__
            self.status='Preparing'
            Thread(target=self.work,args=(action,),daemon=True).start()

    def reconnect(self,old):
        with self.lock:
            if not self.stop.is_set():
                self.status='Reconnecting'
        with _scan_lock:
            if self.stop.is_set():
                return old
            found=scan()
        for devices in found.values():
            for new in devices:
                if new.address==old.address and type(new) is type(old):
                    return new
        raise TimeoutError('Waiting for original ball')

    def work(self,action):
        status='Complete'
        try:
            if not self.stop.is_set():
                with self.lock:
                    self.status='Connecting'
                    toy=self.devices[action]
                try:
                    result=trial.run_selected(toy,self.stop,self.add,lambda:self.level,
                                              gland=self.gland,chorus=self.chorus,cord=self.cord,relink=self.reconnect,
                                              peer=self.partner.signal if self.partner else None)
                except TimeoutError as exc:
                    if self.stop.is_set():
                        status='Stop unconfirmed / Bluetooth timeout'
                        return
                    raise TimeoutError('No Bluetooth reply') from exc
                if result:
                    with self.lock:
                        self.file=result['recording']
                    if not result['stopped']:
                        raise RuntimeError('Final stop was not recorded.')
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


class Twins:
    def __init__(self,gland=False,chorus=False):
        self.lock=Lock()
        self.balls={key:Session(gland,chorus) for key in ('yin','yang')}
        a,b=self.balls.values()
        a.partner,b.partner=b,a
        self.scanning=False
        self.error=''
        self.restarting=False

    def snapshot(self):
        with self.lock:
            return dict(scanning=self.scanning,error=self.error,restarting=self.restarting,
                        **{key:s.snapshot() for key,s in self.balls.items()})

    def discover(self):
        try:
            with _scan_lock:
                found=scan()
            with self.lock:
                for key,s in self.balls.items():
                    with s.lock:
                        if not s.busy:
                            s.devices={secrets.token_hex(12):t for t in found[key]}
                            s.status='Ready' if s.devices else 'Not found'
        except Exception as exc:
            with self.lock:
                self.error=type(exc).__name__+' '+str(exc)[:120]
        finally:
            with self.lock:
                self.scanning=False

    def start(self,action):
        with self.lock:
            key,_,command=action.partition(':')
            if self.restarting and action!='stop':
                raise ValueError('Restart in progress')
            if action=='restart':
                self.restarting=True
                for s in self.balls.values():
                    s.start('stop')
            elif action=='scan':
                if not self.scanning:
                    self.scanning=True
                    self.error=''
                    Thread(target=self.discover,daemon=True).start()
            elif action=='stop':
                for s in self.balls.values():
                    s.start('stop')
            elif key=='both':
                ids=command.split(':')
                if self.scanning or len(ids)!=2 or any(s.busy or k not in s.devices
                        for k,s in zip(ids,self.balls.values())):
                    raise ValueError('Select both devices first.')
                for k,s in zip(ids,self.balls.values()):
                    s.start(k)
            elif key in self.balls:
                if self.scanning and command not in ('stop',) and not command.startswith('level='):
                    raise ValueError('Scanning')
                self.balls[key].start(command)
            else:
                raise ValueError('Unknown board')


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
        if not phone.allow_get(self):
            return
        if self.path=='/example':
            data=(ROOT/'sphero/chronos-example.json.gz').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Encoding','gzip')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        if self.path.startswith('/view?'):
            # Skip already displayed frames. Keep /state for full snapshots.
            cursors=self.path[6:].split(',')
            if len(cursors)!=2 or not all(v.isdecimal() and len(v)<16 for v in cursors):
                return self.reply(400,{})
            snap=self.server.session.snapshot()
            for key,cur in zip(('yin','yang'),cursors):
                b=snap[key]
                b['count']=len(b['rows'])
                first=b['sequence']-b['count']
                b['first']=max(first,int(cur)) if int(cur)<=b['sequence'] else first
                b['rows']=b['rows'][b['first']-first:]
            return self.reply(200,snap)
        if self.path=='/state':
            return self.reply(200,self.server.session.snapshot())
        if self.path=='/':
            page=(ROOT/'sphero/chronos.html').read_bytes()
            import os
            if os.environ.get('COMPASS_TIDE'):
                page=page.replace(b'Compass Cord',b'Compass Tide')
            if hasattr(self.server,'pair_page'):
                page=page.replace(b'<nav aria-label="Physical robots">',b'<nav aria-label="Physical robots"><a href="/phone" title="Pair phone" aria-label="Pair phone" style="color:#95aabf;display:flex"><svg width="20" height="22" viewBox="0 0 20 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="4" y="2" width="12" height="20" rx="3"/><path d="M8 18h4"/></svg></a>')
            return self.reply(200,page.replace(b'__TOKEN__',self.server.token.encode()),'text/html')
        assets={f'/style/{file}':ROOT/'docs/style'/file for file in
                ('pyro.css','pyro.js','site.css','site.js','pin.js')}
        assets['/console.js']=ROOT/'sphero/chronos-console.js'
        if self.path not in assets:
            return self.reply(404,{})
        return self.reply(200,assets[self.path].read_bytes(),
                          'text/css' if self.path.endswith('.css') else 'text/javascript')

    def do_POST(self):
        if (not self.valid() or not phone.paired(self) or self.path!='/action' or
                self.headers.get('Origin')!='http://'+self.server.host or
                self.headers.get('X-Chronos')!=self.server.token):
            return self.reply(403,{})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<80:
                raise ValueError('Bad request')
            action=self.rfile.read(length).decode('ascii')
            if action=='restart' and not self.server.supervised:
                raise ValueError('Restart requires the dashboard launcher')
            self.server.session.start(action)
        except ValueError as exc:
            return self.reply(409,dict(error=str(exc)))
        if action=='restart':
            try:
                self.reply(202,{'restarting':True})
            finally:
                getattr(self.server,'controller',self.server).shutdown()
            return
        self.reply(200,self.server.session.snapshot())


def serve(port=8735,*,gland=False,chorus=False,supervised=False):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.supervised=supervised
    server.host=f'127.0.0.1:{server.server_port}'
    server.session=Twins(gland,chorus)
    server.token=secrets.token_hex(24)
    return server


if __name__=='__main__':
    import argparse,os,subprocess,sys
    parser=argparse.ArgumentParser()
    parser.add_argument('--gland',action='store_true',help='Use gland-modulated acceleration on both boards')
    parser.add_argument('--chorus',action='store_true',help='Use six Chorus ears, curved memory and gland')
    parser.add_argument('--port',type=int,default=8735)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    if not args.worker:
        # A separate process releases WinRT handles even if an SDK thread hangs.
        command=[sys.executable,'-B','-u','-m','pandora.bolt_console','--worker',*sys.argv[1:]]
        while True:
            result=subprocess.run(command)
            if result.returncode!=75:
                raise SystemExit(result.returncode)
    with serve(args.port,gland=args.gland,chorus=args.chorus,supervised=True) as server:
        print('http://'+server.host+'/',flush=True)
        lan=phone.attach(server)
        try:
            server.serve_forever()
        finally:
            if lan:
                lan.shutdown()
                lan.server_close()
    if server.session.restarting:
        deadline=time.monotonic()+12
        while any(s.busy for s in server.session.balls.values()) and time.monotonic()<deadline:
            time.sleep(.05)
        os._exit(75)
