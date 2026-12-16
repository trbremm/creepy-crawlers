"""One physical shoebox test. Stop on the existing web page changes the ticket."""
from pathlib import Path
import argparse,json,threading,time
from queue import Queue
from http.client import HTTPConnection
from pandora.critical_stream import prepare,verify,history,SOURCE,rings,reconnect,save
from .roam import brain,select,stream,ODOMETRY,explore,watch_power,inspect_power,hw


def status():
    conn=HTTPConnection('127.0.0.1',52526,timeout=.55)
    try:
        conn.request('GET','/t1')
        response=conn.getresponse()
        if response.status!=200:raise RuntimeError('website offline')
        return json.loads(response.read())
    finally:conn.close()


class Monitor:
    def __init__(self):
        s=status()
        if s['active']:raise RuntimeError('website already running')
        self.ticket=s['ticket']
        self.off=frozenset(s['off'])
        self.done=threading.Event()
        self.until=None
        self.last=time.monotonic()
        self.reason='closed'

    def watch(self):
        try:
            while not self.done.wait(.15):
                s=status()
                if s['ticket']!=self.ticket or s['active']:
                    self.reason='website stop or session change'
                    return
                self.off=frozenset(s['off'])
                self.last=time.monotonic()
        except Exception:
            self.reason='website unavailable'
        finally:self.done.set()

    def live(self,mode=None,travel=None):
        now=time.monotonic()
        if self.done.is_set():return False
        if now-self.last>1.0:
            self.reason='stale website'
            return False
        if mode=='open' and self.until is None:self.until=now+25
        if self.until is not None and now>=self.until:
            self.reason='trial complete'
            return False
        return True


def trial(p):
    verify(p)
    board,parent=prepare(p)
    if history(SOURCE,rings.grow(rings.write()))['checksum']!=parent['checksum']:
        raise RuntimeError('newer memory available')
    folder=p/'physical'
    if folder.exists():
        from pandora.roam import rows
        trace=rows(folder/'window-01.jsonl')
        if not trace or any(r.get('mode')!='baseline' or r.get('motor')!=0 for r in trace[1:]):
            raise FileExistsError(folder)
        folder=p/'settled'
        if folder.exists():raise FileExistsError(folder)
    run_window(folder,board,parent,'critical_stream')


def run_window(folder,board,parent,core,ticket=None,monitor=None,rotation=None):
    from spherov2.utils import ToyUtil
    mon=monitor or Monitor()
    if ticket is not None and mon.ticket!=ticket:raise RuntimeError('stop or session change')
    watcher=threading.Thread(target=mon.watch,daemon=True)
    watcher.start()
    try:
        with brain(core=core) as call:
            call(dict(board=board,saved=reconnect(parent['state']) if parent['state'] is not None else None),10)
            if not mon.live():return
            with select() as toy:
                if not mon.live():return
                toy.wake()
                power=inspect_power(toy)
                print(power,flush=True)
                if not power['allowed']:raise RuntimeError('power blocked')
                alerts=Queue()
                watch_power(toy,alerts)
                ToyUtil.set_locator_flags(toy,False)
                folder.mkdir()
                toy.drive_control.roll_stop(0)
                try:
                    with stream(toy,ODOMETRY) as frame:
                        settled=0
                        with (folder/'startup.jsonl').open('x') as out:
                            for index in range(75):
                                ts,raw,events=frame()
                                hw.emit(out,dict(t=ts,raw=raw,events=events))
                                if not mon.live() or not alerts.empty():return
                                settled=settled+1 if time.monotonic()-ts<.25 and sum(x*x for x in hw.planar(raw['velocity']))<.0001 else 0
                                if settled>=10 and index>=39:break
                            if settled<10:raise RuntimeError('T1 moving during startup')
                        explore(toy,frame,call,power,alerts,folder,board,parent,mon.live,lambda sample:mon.off,rotation=rotation)
                        toy.drive_control.roll_stop(0)
                        quiet=0
                        with (folder/'settling.jsonl').open('x') as out:
                            for _ in range(75):
                                ts,raw,events=frame()
                                hw.emit(out,dict(t=ts,raw=raw,events=events))
                                quiet=quiet+1 if time.monotonic()-ts<.25 and sum(x*x for x in hw.planar(raw['velocity']))<.0001 else 0
                                if quiet>=5:break
                        save(folder/'stop.json',dict(reason=mon.reason,quiet=quiet))
                        print(mon.reason,'quiet frames',quiet,flush=True)
                finally:toy.drive_control.roll_stop(0)
    finally:
        mon.done.set()
        watcher.join()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--arm',action='store_true',required=True)
    trial(parser.parse_args().folder)

