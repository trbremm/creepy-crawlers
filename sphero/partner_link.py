"""Transport for the paired runner. No code meanings or steering rules."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from time import monotonic

from .prism_ir import encode
from .whole_ports import integers


def colors(key, actions):
    front = integers(actions["front"], [(0, 32)]*3)
    back = integers(actions["back"], [(0, 32)]*3)
    # SPRK+ has only a blue aiming lamp at the rear.
    return front + (back if key == "yin" else [0, 0, back[2]])


def display(toy, key, rgb):
    """Check device replies. spherov2 setters discard the response."""
    integers(rgb, [(0, 32)]*6)
    if key == "yin":
        from spherov2.commands.io import IO
        from spherov2.controls.v2 import Processors
        toy._execute(IO._encode(toy, 28, Processors.PRIMARY, [63, *rgb])).check_error()
    elif key == "yang":
        from spherov2.commands.sphero import Sphero
        toy._execute(Sphero._encode(toy, 32, None, rgb[:3])).check_error()
        toy._execute(Sphero._encode(toy, 33, None, rgb[5:])).check_error()
    else:
        raise ValueError(key)
    return rgb


class Link:
    """One link per session. Never wait for the other motor loop or queue LED bursts."""
    def __init__(self, toys, *, writer=display):
        self.toys = toys
        self.writer = writer
        self.lock = Lock()
        self.pool = ThreadPoolExecutor(len(toys))
        self.frames = {k:0 for k in toys}
        self.mail = {k:deque(maxlen=4) for k in toys}
        self.pending = {}
        self.applied = {}
        self.tx = {}

    def inputs(self, key, packet):
        ports = packet["ports"]
        if key in self.pending and self.pending[key].done():
            self.applied[key] = self.pending[key].result()
            del self.pending[key]
        if key in self.applied:
            ports["applied_leds"] = self.applied[key]
        if len(self.toys)==2:
            ports.pop("message",None)
            if self.tx.get(key) is not None:
                ports["applied_ir"] = self.tx[key]
            # One use per send. Keep the latest completed, preceding peer
            # tick. Discard old messages if the device streams drift apart.
            with self.lock:
                inbox = self.mail[key]
                latest = None
                now = monotonic()
                # With independent BLE clocks, a fast sender may get many
                # frames ahead. An older sample can still cross after 100 ms.
                while inbox and self.frames[key] and (
                        inbox[0][0] < self.frames[key] or now-inbox[0][1] >= .1):
                    latest = inbox.popleft()
                if latest and now-latest[1] < .35 and latest[2] is not None:
                    ports["message"] = latest[2][:1]
        return packet

    def outputs(self, key, intent):
        actions = intent["actions"]
        n = self.frames[key]
        rgb = colors(key, actions)
        tx = None
        if len(self.toys)==2:
            fields = encode(actions["ir"])
            tx = fields if any(fields[1:]) else None
            self.tx[key] = tx
            other = "yang" if key=="yin" else "yin"
            with self.lock:
                self.mail[other].append((n,monotonic(),tx))
        # At most one outstanding transaction per body. Motor and stop
        # decisions never wait on a colour acknowledgment.
        if n%4==0 and key not in self.pending and self.applied.get(key)!=rgb:
            self.pending[key] = self.pool.submit(self.writer,self.toys[key],key,rgb)
        self.frames[key] += 1
        return dict(tx=tx,rgb=rgb)

    def finish(self, key):
        # Called after the corresponding motor loop stops, even when the
        # other animal continues. A partially failed transaction needs cleanup.
        job = self.pending.pop(key,None)
        last = self.applied.pop(key,None)
        try:
            if job is not None:
                job.result()
        finally:
            if job is not None or last is not None:
                self.writer(self.toys[key],key,[0]*6)

    def close(self):
        self.pool.shutdown(wait=True)
        from contextlib import ExitStack
        with ExitStack() as stack:
            for key in self.toys:
                stack.callback(self.finish,key)
