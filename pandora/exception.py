"""An exception to a useful tactile rule. Same simulation for every readout."""
import copy
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np

from .grain import ROOT, save
from .rare import world, tick, checkpoint, FORKS
from volumes.exception import Student, MODES

REQUEST = dict(request="Let's try it. Let surprise temporarily protect a memory while reducing confidence in its prediction. Can Frankenbolt learn an exception without abandoning a useful generalization? Then run the five-way sleep experiment again.",
               operation="pandora/exception.py", body="simulated moving strip",
               missing=["autonomous sleep", "learned confidence schedule", "physical transfer"])
SEEDS = range(5201, 5233)


def terrain(seed):
    env = world(seed)
    zone = env[0][0]
    x = zone[0][0]
    # The helpful side is fixed by the world before the first movement.
    pushes = zone[0][1]*4
    zone[0] = (x, pushes)
    zone[1] = (x+np.array([.025, 0.]), pushes.copy())
    # Four safe reminders during the delay. Never repeat the changed contact.
    for i in (99, 119, 139, 159):
        env[1][i] = (0, 1)
    return env


def test(b, env, good):
    """First choice at three textures before feedback. Same fluctuation."""
    state = b.rng.bit_generator.state
    t = b.tissue
    x = env[0][0][0][0]
    row = {}
    for key, dx in (("target", 0.), ("trained", .025), ("new", .015)):
        b.rng.bit_generator.state = state
        a = b.approach(x + np.array([dx, 0.]), np.array([1., 0.]), probe=True)
        row[key] = int(a["request"][0] > 0)
        row[key+"_request"] = float(a["request"][0])
        if key == "target":
            w = t.key(b.stationary, b.motors[good])
            j = int(w.argmax())
            present = bool(w[j] > t.cfg["match"])
            row.update(present=present, ttl=int(t.ttl[j]) if present else 0,
                       upkeep=t.expense()+.15, rows=len(t.address))
    b.rng.bit_generator.state = state
    return row


def prior(board, seed, env, folder):
    b = Student(board, seed+10000, "old")
    body = (np.array([3., 0.]), 0.)
    for i in range(80):
        body, _ = tick(b, env, body, i)
    assert not b.tissue.ttl.any()
    checkpoint(folder/f"prior-{seed}.npz", b, body)
    return b, body


def start(board, seed, folder, mode):
    b = Student(board, seed+10000, mode)
    body = checkpoint(folder/f"prior-{seed}.npz", b)
    b.tissue.ttl = np.zeros(len(b.tissue.address), dtype=int)
    b.tissue.shield = b.tissue.ttl.copy()
    return b, body


def encounter(b, env, body, good, force):
    env = copy.deepcopy(env)
    env[0][0][0][1][good] = force
    env[1][192] = (0, 0)  # recall available
    return tick(b, env, body, 192)


def follow(b, env, body, good, force):
    # Same 12 opportunities in both possible futures. First return open,
    # then the original randomized recall interruptions permit resampling.
    b, env = copy.deepcopy(b), copy.deepcopy(env)
    env[0][0][0][1][good] = force
    events = []
    for i in range(16):
        index = 192 if i == 0 else 79
        env[1][index] = (0, 1 if i%4 == 3 else 0)
        body, e = tick(b, env, body, index)
        events.append(e)
    return dict(events=events, end=test(b, env, good))


def branches(b, body, env, good, force):
    results = {}
    for arm in FORKS:
        twin, load = copy.deepcopy(b), body
        for i in range(160, 192):
            load, _ = tick(twin, env, load, i, None if arm == "wake" else arm)
        row = dict(first=test(twin, env, good))
        row["lasting"] = follow(twin, env, load, good, force)
        row["accident"] = follow(twin, env, load, good, -.1)
        # Separate no-feedback twin. The first mark should expire by itself.
        for i in range(192, 209):
            load, _ = tick(twin, env, load, i, "rest")
        row["expired"] = test(twin, env, good)
        assert not twin.tissue.ttl.any()
        results[arm] = row
    return results


def experiment(folder, board, seed, force=1.65):
    env = terrain(seed)
    good = int(env[0][0][0][1].argmin())
    original, initial = prior(board, seed, env, folder)
    before = test(original, env, good)
    live, observed = encounter(original, env, initial, good, force)
    rows = []
    for mode in MODES:
        b, body = start(board, seed, folder, mode)
        assert test(b, env, good) == before
        body, event = encounter(b, env, body, good, force)
        assert observed == event and np.array_equal(body[0], live[0]) and body[1] == live[1]
        immediate = test(b, env, good)
        for i in range(80, 160):
            body, _ = tick(b, env, body, i)
        delayed = test(b, env, good)
        rows.append(dict(seed=seed, mode=mode, good=good, before=before, event=event,
                         immediate=immediate, delayed=delayed, forks=branches(b,body,env,good,force)))
    return rows


def worker(folder, offset):
    def guard(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise RuntimeError(event)
    sys.addaudithook(guard)
    from mendel import exception
    board = exception.grow(json.loads((folder/"genome.json").read_bytes()))
    for seed in SEEDS[offset::3]:
        rows = experiment(folder, board, seed)
        (folder/f"{seed}.json.gz").write_bytes(gzip.compress(json.dumps(rows,allow_nan=False).encode(),mtime=0))
    assert not any(n.startswith(("pandora.hive","agent_shelf","openai")) for n in sys.modules)


def run(folder):
    from mendel import exception
    save(folder/"request.json", REQUEST)
    card = exception.write(json.loads((ROOT/"frankenbolt-rare/result/genome.json").read_bytes()))
    save(folder/"genome.json", card)
    save(folder/"board.json", exception.grow(card))
    jobs = [subprocess.Popen([sys.executable, "-B", "-m", "pandora.exception",
                              str(folder.resolve()), str(i)], cwd=ROOT) for i in range(3)]
    status = [job.wait() for job in jobs]
    if any(status):
        raise RuntimeError(status)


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
    worker(Path(sys.argv[1]), int(sys.argv[2]))
