"""Two isolated Prism workers. Only the emitted channel crosses the relay."""
import argparse
from contextlib import contextmanager, ExitStack
import json
import math
from pathlib import Path
import subprocess
import time
from queue import Queue
from threading import Thread

from .prism import ROOT, FILES, aster, mendel, digest, load, save
from sphero.hardware import emit, planar
from sphero.prism_ir import encode, read, receptors, send

GOAL = "Plug their infrared communication organ to the brain"
NAMES = ("SB-978B", "SK-D4ED")


@contextmanager
def worker(board, saved=None):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs", "./volumes/prism.mjs")
    with subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as proc:
        replies = Queue()
        def listen():
            for line in proc.stdout:
                replies.put(line)
        thread = Thread(target=listen, daemon=True)
        thread.start()
        def call(**msg):
            emit(proc.stdin,msg)
            answer = json.loads(replies.get(timeout=5))
            if answer["attempts"]:
                raise RuntimeError("network")
            return answer
        try:
            call(board=board,saved=saved)
            yield call
        finally:
            proc.stdin.close()
            proc.wait(timeout=5)
            thread.join()


def step(brains, samples, previous, mode, toy=None):
    frames = []
    for i, (brain, sample) in enumerate(zip(brains,samples,strict=True)):
        ports = dict(sample["ports"])
        if previous[i] is not None:
            ports["applied_ir"] = previous[i]
        if mode == "relay" and previous[1-i] is not None:
            ports["message"] = previous[1-i][:1]
        packet = dict(sample,ports=ports)
        answer = brain(samples=[packet])
        intent = answer["rows"][0]
        action = intent["actions"]["ir"]
        fields = encode(action)
        applied = None
        if mode in ("relay","cut") and any(fields[1:]):
            applied = fields
        if mode == "native" and i == 0:
            applied = send(toy,action)
        frames.append(dict(sample=packet,action=action,applied=applied,
                           motor_intent=[min(20,round(intent["speed"]*936)),
                                         round(math.degrees(intent["heading"]))],
                           writes=intent["aster"]["writes"]))
    return frames


def packet(t,velocity):
    return dict(t=t,velocity=velocity,light=0,ports=dict(velocity=velocity,
                speed=[math.hypot(*velocity)],applied_roll=[0,0]))


@contextmanager
def velocities(toy):
    sensors = toy.sensor_control
    latest = Queue()
    def receive(raw):
        if "velocity" not in raw:
            return
        latest.put((time.monotonic(),planar(raw["velocity"])))
    sensors.add_sensor_data_listener(receive)
    try:
        sensors.set_interval(100)
        sensors.enable("velocity")
        def take():
            stamp,v = latest.get(timeout=1)
            while not latest.empty():
                stamp,v = latest.get_nowait()
            if time.monotonic()-stamp > .35:
                raise TimeoutError("stale velocity")
            return v
        yield take
    finally:
        sensors.remove_sensor_data_listener(receive)
        sensors.disable("velocity")


def hardware(mode,path,steps):
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    from spherov2.toy.sprk2 import Sprk2
    from sphero.curious_t1 import ADDRESS
    if mode not in ("listen","native","relay"):
        raise ValueError(mode)
    board = mendel.grow(load(ROOT/"frankenbolt-prism/genome.json"))
    names = NAMES if mode == "relay" else NAMES[:1]
    devices = scanner.find_toys(toy_types=(BOLT,Sprk2))
    with ExitStack() as stack:
        brains = [stack.enter_context(worker(board)) for _ in names]
        toys = []
        for name,kind in zip(names,(BOLT,Sprk2)):
            toy, = [d for d in devices if d.name==name and isinstance(d,kind)
                    and (kind is Sprk2 or d.address.upper()==ADDRESS)]
            stack.enter_context(toy)
            toy.wake()
            toys.append(toy)
        streams = [stack.enter_context(velocities(d)) for d in toys]
        out = stack.enter_context(path.open("x",encoding="utf-8"))
        emit(out,dict(mode=mode,names=names,board=digest(board),motors=False))
        previous = [None]*len(names)
        for k in range(steps):
            raw = read(toys[0]) if mode != "relay" else None
            samples = [packet(k/10,take()) for take in streams]
            if raw is not None:
                samples[0]["ports"].update(receptors(raw))
            frames = step(brains,samples,previous,mode,toys[0])
            emit(out,dict(tick=k,registers=raw,frames=frames))
            previous = [f["applied"] for f in frames]
    print(mode,steps,path)


CAPTURES = ROOT/"sphero/results/prism-ir"


def replay(board, samples, saved=None):
    with worker(board,saved) as call:
        return call(samples=samples)


def rounded(row):
    return [min(20,round(row["speed"]*936)),round(math.degrees(row["heading"]))]


def audit(board, mode):
    path = CAPTURES/f"prism-{mode}.jsonl"
    header,*rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    names = list(NAMES if mode=="relay" else NAMES[:1])
    if header != dict(mode=mode,names=names,board=digest(board),motors=False) or len(rows)<2:
        raise ValueError("Invalid stationary recording")
    results = {}
    for i,name in enumerate(names):
        frames = [r["frames"][i] for r in rows]
        samples = []
        for k,(row,frame) in enumerate(zip(rows,frames)):
            expected = packet(k/10,frame["sample"]["velocity"])
            if mode != "relay":
                expected["ports"].update(receptors(row["registers"]))
            if k:
                prev = rows[k-1]["frames"]
                if prev[i]["applied"] is not None:
                    expected["ports"]["applied_ir"] = prev[i]["applied"]
                if mode=="relay" and prev[1-i]["applied"] is not None:
                    expected["ports"]["message"] = prev[1-i]["applied"][:1]
            if expected != frame["sample"] or row["tick"]!=k:
                raise ValueError("Transport mismatch")
            samples.append(expected)
        full = replay(board,samples)
        mid = len(samples)//2
        head = replay(board,samples[:mid])
        tail = replay(board,samples[mid:],head["state"])
        if (head["rows"]+tail["rows"]!=full["rows"] or tail["state"]!=full["state"]
                or full["state"]["aster"]["writes"]!=len(samples)-1):
            raise ValueError("Learning or restart mismatch")
        for r,frame in zip(full["rows"],frames):
            action = r["actions"]["ir"]
            fields = encode(action)
            applied = fields if mode!="listen" and any(fields[1:]) else None
            if (action!=frame["action"] or applied!=frame["applied"] or
                    rounded(r)!=frame["motor_intent"] or r["aster"]["writes"]!=frame["writes"]):
                raise ValueError("Intent mismatch")
        report = dict(ticks=len(samples),restart=True,writes=full["state"]["aster"]["writes"],
                      sent=sum(f["applied"] is not None for f in frames),
                      channels=sorted({f["applied"][0] for f in frames if f["applied"]}),
                      received=sum("message" in s["ports"] for s in samples))
        if mode=="relay":
            cut = [dict(s,ports={k:v for k,v in s["ports"].items() if k!="message"}) for s in samples]
            other = replay(board,cut)
            if full["rows"][0]!=other["rows"][0]:
                raise ValueError("First action changed")
            report["changedCommands"] = sum(rounded(a)!=rounded(b)
                for a,b in zip(full["rows"],other["rows"]))
            report["peakHeadingDeltaDegrees"] = max(abs(math.degrees(a["heading"]-b["heading"]))
                for a,b in zip(full["rows"],other["rows"]))
            # Hold the pulse timing fixed and vary only the channel.
            swapped = [dict(s,ports=dict(s["ports"],message=[7])) if "message" in s["ports"]
                       else s for s in samples]
            control = replay(board,swapped)
            report["channelChanges"] = sum(rounded(a)!=rounded(b)
                for a,b in zip(full["rows"],control["rows"]))
            report["channelChangesTissue"] = full["state"]["bend"]!=control["state"]["bend"]
            report["changedTissue"] = full["state"]["bend"]!=other["state"]["bend"]
        results[name] = report
    return dict(capture=digest([header,*rows]),brains=results)


def study(request,folder,verify=False):
    if request!=GOAL:
        raise ValueError("Different IR request")
    folder=Path(folder)
    if not verify:
        folder.mkdir(parents=True,exist_ok=False)
    genome=mendel.write()
    board=mendel.grow(genome)
    receipt=dict(request=request,operation="pandora/prism_ir.py",body="Frankenbolt",
                 hardware=False,board=digest(board),source=digest([
                    (ROOT/f).read_text(encoding="utf-8-sig") for f in FILES+
                    ["pandora/prism_ir.py","sphero/prism_ir.py","volumes/curious.mjs",
                     "volumes/aster.mjs","pandora/rings.mjs"]]))
    result={mode:audit(board,mode) for mode in ("listen","native","relay")}
    for name,value in (("request",receipt),("genome",genome),("results",result)):
        path=folder/(name+".json")
        if verify:
            if load(path)!=value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path,value)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stationary Prism bench. No motor output.")
    parser.add_argument("mode",choices=("listen","native","relay"))
    parser.add_argument("output",type=Path)
    parser.add_argument("--steps",type=int,choices=range(2,61),default=16)
    opts = parser.parse_args()
    hardware(opts.mode,opts.output,opts.steps)
