"""Run the existing offline twin protocol without requiring archived baseline seeds."""
import hashlib
import json
import subprocess
import numpy as np
from volumes.forecast_tree import ForecastTree
from volumes.horizon_transfer import Rolling
from .horizon_memory import HOME, episodes, write

FILES = ["pandora/fractal_t1.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
         "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs","volumes/fractal.mjs"]


def simulate(board,seed):
    cmd = ["node","--permission",*["--allow-fs-read="+f for f in FILES],FILES[0]]
    spec = board["tree"]
    trees = [ForecastTree(spec,True) for _ in range(2)]
    ring = Rolling(board)
    frames = []
    with subprocess.Popen(cmd,cwd=HOME.parent,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def send(obj):
            print(json.dumps(obj,allow_nan=False),file=proc.stdin,flush=True)
        send(dict(board=board,seed=seed,ticks=500))
        for t in range(spec["period"],500,spec["period"]):
            frame = json.loads(proc.stdout.readline())
            assert frame["t"] == t
            frames.append(frame)
            if t == 250:
                old, previous = trees, ring
                trees = [ForecastTree(spec,True,json.loads(json.dumps(v.save()))) for v in old]
                ring = Rolling(board,json.loads(json.dumps(previous.save())))
            def step(parts):
                return [v.step(r["signal"])["signal"] for v,r in zip(parts,frame["roots"],strict=True)]
            signals = step(trees)
            args = (frame, signals, board["volume"]["body"]["drive"])
            out = ring.step(*args)
            if t == 250:
                assert signals == step(old)
                assert [v.save() for v in trees] == [v.save() for v in old]
                assert previous.step(*args) == out and previous.save() == ring.save()
            send(dict(full=out["pulse"],probes=out["probes"]))
        record = json.loads(proc.stdout.readline())
        proc.stdin.close()
        assert proc.wait() == 0 and record["attempts"] == 0
    data = episodes(board,frames)
    np.testing.assert_array_equal(write(board,data).rest,ring.tissue.rest)
    checks = record["tests"]
    assert all(c["restored"] == 0 for c in checks)
    return data, dict(digest=hashlib.sha256(json.dumps([record,data,ring.save()]).encode()).hexdigest(),
                      probes=checks, reload=250, attempts=record["attempts"])
