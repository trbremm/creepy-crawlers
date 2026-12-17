"""Pandora owns the run until Stop. No browser motor or heading inputs."""
import math
import secrets
from .bolt_catalogue import Scope
import threading
import traceback

from .workbench import _bluetooth
from .pair_brains import catalogue, defaults

NAMES = ("yin","yang")


class Pair:
    def __init__(self):
        self.lock = threading.RLock()
        self.ticket = secrets.token_hex(16)
        self.active = False
        self.selected = set()
        self.stopped = set()
        self.readings = {}
        self.status = "Ready"
        self.limit = 255
        self.scopes = {}
        self.options = catalogue()
        self.brains = defaults(self.options)

    def snapshot(self):
        with self.lock:
            return dict(brains=self.brains.copy(), brainOptions=self.options, active=self.active, ticket=self.ticket, status=self.status,
                        selected=sorted(self.selected), stopped=sorted(self.stopped),
                        readings=self.readings.copy(), limit=self.limit, maxLimit=255, continuous=True)

    def report(self, key, t, speed, motor, heading, mode, velocity):
        with self.lock:
            last = self.readings.get(key, {})
            scope = self.scopes[key]
            before = scope.xy.copy()
            scope.observe(dict(t=t,velocity=velocity,ports={}))
            distance = last.get("distance",0) + math.dist(before,scope.xy)
            self.readings[key] = dict(path=scope.path.copy(), distance=distance, t=round(t,2), speed=round(speed*100,1), motor=motor,
                                      heading=heading, mode=mode, peak=max(last.get("peak",0),motor))
            if not self.stopped:
                self.status = "Live"

    def live(self, key):
        with self.lock:
            return self.active and key in self.selected and key not in self.stopped

    def request(self, data):
        if not isinstance(data,dict):
            raise ValueError()
        op = data.get("op")
        target = data.get("target","both")
        if target not in (*NAMES,"both"):
            raise ValueError()
        names = set(NAMES) if target=="both" else {target}
        with self.lock:
            if op=="stop":
                self.ticket = secrets.token_hex(16)
                if self.active:
                    self.stopped.update(self.selected & names)
                    if self.stopped:
                        self.status = "Stop requested · "+" and ".join(sorted(self.stopped))
                return self.snapshot()
            if op=="brain":
                key=data.get("brain")
                if (set(data)!={"op","target","brain","ticket"} or target not in NAMES
                        or self.active or data["ticket"]!=self.ticket or not isinstance(key,str)
                        or key not in self.options[target]):
                    raise ValueError()
                if key != self.brains[target]:
                    self.readings.pop(target, None)
                    self.status = "Ready"
                self.brains[target]=key
                self.ticket=secrets.token_hex(16)
                return self.snapshot()
            if type(data.get("limit")) is not int or not 0<=data["limit"]<=255:
                raise ValueError()
            if op=="cap" and set(data)=={"op","ticket","limit"}:
                if not self.active or data["ticket"]!=self.ticket:
                    raise ValueError()
                self.limit=data["limit"]
                return self.snapshot()
            if (op!="start" or set(data)!={"op","ticket","target","limit"}
                    or data["ticket"]!=self.ticket or self.active):
                raise ValueError()
            if not _bluetooth.acquire(False):
                raise RuntimeError()
            self.selected, self.stopped, self.readings = names, set(), {}
            self.scopes = {key:Scope() for key in names}
            self.limit = data["limit"]
            self.active = True
            self.status = "Finding "+target+"…"
            self.ticket = secrets.token_hex(16)
            threading.Thread(target=self.worker,args=(target,),daemon=False).start()
            return self.snapshot()

    def worker(self,target):
        status = "Interrupted · Check the balls"
        try:
            from .paired_roll import run
            run(target,lambda:self.limit,None,self.live,self.report,brains=self.brains.copy())
            status = "Run ended · stop commands sent" if self.readings else "Cancelled"
        except Exception as exc:
            traceback.print_exc()
            status = "Check the balls · "+(str(exc)[:65] if isinstance(exc,RuntimeError) else type(exc).__name__)
        finally:
            with self.lock:
                self.status = status
                self.active = False
                self.ticket = secrets.token_hex(16)
                _bluetooth.release()
