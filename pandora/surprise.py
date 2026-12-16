"""One unexpected push on a familiar contact. Unmodified omission learner."""
import copy
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from .grain import ROOT, save
from .rare import life, world, tick, checkpoint, SEEDS, FORKS

REQUEST = dict(request="Do it", operation="pandora/surprise.py", body="simulated moving strip",
               goal="Can a single surprise overturn a lifetime of learned insignificance?",
               missing=["autonomous sleep", "physical transfer"])


def measure(b, env, side, draws):
    state = b.rng.bit_generator.state
    t = b.tissue
    result = {}
    for j in (0, 1):
        tex = env[0][0][j][0]
        b.rng.bit_generator.state = state
        turns = []
        for _ in range(draws):
            out = b.approach(tex, np.array([1., 0.]), probe=True)
            turns.append(int(out["request"][0] > 0))
        result["target" if j == 0 else "neighbor"] = turns
        if j == 0:
            w = t.key(b.stationary, b.motors[side])
            k = int(w.argmax())
            result["present"] = bool(w[k] > t.cfg["match"])
            result["credit"] = float(t.credit[k].mean()) if result["present"] else None
            result["avoid"] = turns.count(1-side)
    b.rng.bit_generator.state = state
    return result


def encounter(base, body, env, blocked, magnitude, risky=None):
    b = copy.deepcopy(base)
    # Condition the independent recall coin for just this encounter.
    rng = copy.deepcopy(b.mask_rng)
    while True:
        b.mask_rng = copy.deepcopy(rng)
        if bool(rng.integers(2)) == blocked:
            break
    branch = copy.deepcopy(env)
    branch[1][79] = (0, 0)  # extra tick after the original 80
    if magnitude is not None:
        # The matched ordinary fork identifies the move before feedback.
        # Only this move becomes risky. The animal never sees the alternative.
        assert risky in (0, 1)
        branch[0][0][0][1][risky] = magnitude
    body, event = tick(b, branch, body, 79)
    assert event["known"] and event["blocked"] == blocked
    b.mask_rng = copy.deepcopy(base.mask_rng)
    b.mask_rng.integers(2)
    return b, body, event


def experiment(board, seed, path, magnitude=1.65, draws=32):
    env = world(seed)
    b = life(board, seed, "adaptive")
    body = (np.array([3., 0.]), 0.)
    for i in range(80):
        body, _ = tick(b, env, body, i)
    cp = path / f"prior-{seed}.npz"
    checkpoint(cp, b, body)
    resumed = life(board, seed, "adaptive")
    restored = checkpoint(cp, resumed)
    rows = []
    for blocked in (False, True):
        normal, ordinary, control = encounter(resumed, restored, env, blocked, None)
        shock, struck, event = encounter(resumed, restored, env, blocked, magnitude, control['side'])
        direct, live, observed = encounter(b, body, env, blocked, magnitude, control['side'])
        assert observed == event and np.array_equal(live[0], struck[0]) and live[1] == struck[1]
        assert control["request"] == event["request"]
        side = event["side"]
        assert measure(direct, env, side, draws) == measure(shock, env, side, draws)
        reset = copy.deepcopy(shock)
        reset.tissue.credit[:] = normal.tissue.credit
        for mode, animal, start, e in (("normal", normal, ordinary, control),
                                       ("shock", shock, struck, event),
                                       ("reset", reset, struck, event)):
            row = dict(seed=seed, blocked=blocked, mode=mode, event=e,
                       immediate=measure(animal, env, side, draws))
            trace = []
            for i in range(80, 160):
                start, step = tick(animal, env, start, i)
                assert step["zone"] == 1
                trace.append(step)
            row["delay"] = trace
            row["later"] = measure(animal, env, side, draws)
            for arm in FORKS:
                twin = copy.deepcopy(animal)
                load = start
                for i in range(160, 192):
                    load, step = tick(twin, env, load, i, None if arm == "wake" else arm)
                row[arm] = measure(twin, env, side, draws)
            rows.append(row)
    return rows


def worker(folder):
    def guard(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise RuntimeError(event)
    sys.addaudithook(guard)
    from mendel import rare
    board = rare.grow(json.loads((folder/"genome.json").read_bytes()))
    save(folder/"board.json", board)
    rows = [r for seed in SEEDS for r in experiment(board, seed, folder)]
    assert not any(n.startswith(("pandora.hive", "agent_shelf", "openai")) for n in sys.modules)
    (folder/"results.json.gz").write_bytes(gzip.compress(json.dumps(rows, allow_nan=False).encode(), mtime=0))


def run(folder):
    save(folder/"request.json", REQUEST)
    save(folder/"genome.json", json.loads((ROOT/"frankenbolt-rare/result/genome.json").read_bytes()))
    subprocess.run([sys.executable, "-B", "-m", "pandora.surprise", str(folder.resolve())], cwd=ROOT, check=True)


def grow(request, folder):
    if request != REQUEST["request"]:
        raise ValueError(request)
    p = Path(folder)
    p.mkdir(parents=True)
    run(p)
    return dict(histories=len(SEEDS), branches=6*len(SEEDS), forks=30*len(SEEDS))


def verify(folder):
    with tempfile.TemporaryDirectory() as name:
        p = Path(name)
        run(p)
        for file in p.iterdir():
            original = Path(folder)/file.name
            if file.suffix == ".npz":
                with np.load(file) as a, np.load(original) as b:
                    if a.files != b.files or any(not np.array_equal(a[k], b[k]) for k in a.files):
                        raise ValueError(file)
            elif file.read_bytes() != original.read_bytes():
                raise ValueError(file)
    return dict(replayed=True, histories=len(SEEDS), forks=30*len(SEEDS))


if __name__ == "__main__":
    worker(Path(sys.argv[1]))
