"""Pandora delayed flash bench. python -m pandora.chorus_choice runs isolated workers."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from mendel import chorus
from volumes.chorus_choice import compile_cloud, school, sense, motor
from .chorus import save, same

GOAL = "Give a living creature the four-slice memory geometry and see whether remembering longer actually changes its decisions."
ARMS = ["flat", "flat_thin", "arrow", "arrow_wide"]
DELAYS = [4, 22]
SEEDS = [71, 72, 73]
PAIRS = 96
ROOT = Path(__file__).resolve().parents[1]
REQUEST = dict(operation="pandora/chorus_choice.py", request=GOAL, arms=ARMS,
               seeds=SEEDS, delays=DELAYS, pairs=PAIRS, hardware=False, hive=False,
               points=600, gain=1.5, school_ticks=9000, version=1)


def paired(a):
    return np.repeat(a, 2, axis=0)


def histories(net, seed, delay, port):
    # Independent histories, common noise within pairs. While clamped the
    # actuator delivers zero and velocity is identically zero.
    rng = np.random.default_rng([seed, delay, 117])
    x = np.zeros((2 * PAIRS, len(net["inp"])))
    for t in range(-48, 0):
        light = paired(rng.choice([-1., 1.], PAIRS))
        if t == -delay:
            light[::2], light[1::2] = -1., 1.
        x = sense(net, x, light, 0., paired(rng.standard_normal((PAIRS, x.shape[1]))))
        _, requested = motor(x, port)
        if not np.isfinite(requested).all():
            raise ValueError("Invalid restrained intent")
    return x


def roll(body, net, port, x, seed, delay, cut):
    rng = np.random.default_rng([seed, delay, 118])
    velocity = np.zeros(len(x))
    trace = []
    for t in range(4):
        light = paired(rng.choice([-1., 1.], PAIRS))
        sensor = velocity if cut != "deaf" else np.zeros_like(velocity)
        x = sense(net, x, light, sensor, paired(rng.standard_normal((PAIRS, x.shape[1]))))
        projection, requested = motor(x, port)
        allowed = requested.clip(-.65, .65)
        delivered = allowed if cut != "motor" else np.zeros_like(allowed)
        print(json.dumps(dict(reset=t == 0, commands=delivered.tolist()), allow_nan=False),
              file=body.stdin, flush=True)
        result = json.loads(body.stdout.readline())
        if result["attempts"]:
            raise ValueError("Twin attempted network")
        position, velocity = np.array(result["rows"]).T
        trace.append(np.stack([light, sensor, projection, requested, allowed, delivered,
                               position, velocity], axis=1))
    return np.stack(trace)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def trial(body, net, port, x, seed, delay):
    def run(cut, state=x):
        return roll(body, net, port, state, seed, delay, cut)

    live = run("live")
    swapped = run("swap", x[np.arange(len(x)) ^ 1])
    erased = run("erase", np.zeros_like(x))
    stopped = run("motor")
    deaf = run("deaf")
    require(np.array_equal(live, run("restore")), "failed restoration")
    require(np.array_equal(live[:, ::2], swapped[:, 1::2]) and
            np.array_equal(live[:, 1::2], swapped[:, ::2]), "leak outside field")
    require(np.array_equal(erased[:, ::2], erased[:, 1::2]), "cue bypass")
    require(np.array_equal(live[0, :, :5], stopped[0, :, :5]) and
            not stopped[:, :, 5:].any(), "motor bypass")
    require(np.array_equal(live[0], deaf[0]) and
            np.any(live[1, :, 3] != deaf[1, :, 3]), "missing feedback")
    # Only the evaluator sees which side was signalled.
    target = np.tile([-1, 1], PAIRS)
    def score(a):
        return int(np.sum(a * target > 0))
    def flips(a):
        return int(np.sum(a[::2] * a[1::2] < 0))
    return dict(delay=delay, r2=float(np.corrcoef(live[0, :, 2], target)[0, 1] ** 2),
                first=score(live[0, :, 5]), final=score(live[-1, :, 6]),
                swapped_first=score(swapped[0, :, 5]), swapped_final=score(swapped[-1, :, 6]),
                erased_first=score(erased[0, :, 5]), erased_final=score(erased[-1, :, 6]),
                motor_pairs=flips(live[0, :, 5]), side_pairs=flips(live[-1, :, 6]),
                deaf_final=score(deaf[-1, :, 6]),
                example=live[:, :2].round(9).tolist())


def worker(folder, resume):
    attempts = []
    def offline(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system")) or (
                event == "import" and args[0].split(".")[0] in {"hive", "openai", "ollama"}):
            attempts.append(event)
            raise RuntimeError("offline")
    rows = []
    with subprocess.Popen(["node", "--permission", "--allow-fs-read=docs/sphero",
                           "--allow-fs-read=pandora/chorus_choice.mjs", "pandora/chorus_choice.mjs"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as body:
        sys.addaudithook(offline)
        try:
            for seed in SEEDS:
                for arm in ARMS:
                    path = folder / f"{seed}-{arm}.npz"
                    if resume:
                        with np.load(path, allow_pickle=False) as data:
                            net = dict(data)
                        ports, states = net.pop("ports"), net.pop("states")
                    else:
                        board = chorus.grow(chorus.write(points=600, seed=seed, arms=["fixed"]))
                        net = compile_cloud(board, arm)
                        ports = school(net, seed, DELAYS)
                        states = np.stack([histories(net, seed, d, p) for d, p in zip(DELAYS, ports.T)])
                        np.savez(path, **net, ports=ports, states=states)
                    for d, p, x in zip(DELAYS, ports.T, states):
                        rows.append(dict(seed=seed, arm=arm, links=int(np.count_nonzero(net["w"])),
                                         **trial(body, net, p, x, seed, d)))
        finally:
            body.stdin.close()
    require(not attempts and body.returncode == 0, "offline worker failed")
    save(folder / f"{resume}.json", rows)


def replay():
    with tempfile.TemporaryDirectory() as tmp:
        runs = []
        for mode in ("learn", "restart"):
            subprocess.run([sys.executable, "-B", "-m", "pandora.chorus_choice", tmp, mode],
                           cwd=ROOT, check=True, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"))
            runs.append(json.loads((Path(tmp) / f"{mode == 'restart'}.json").read_bytes()))
        require(runs[0] == runs[1], "restart mismatch")
        return runs[0]


def grow(request, folder):
    require(request == GOAL, GOAL)
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path / "request.json", REQUEST)
    rows = replay()
    save(path / "choices.json", rows)
    return dict(rows=len(rows), restarted=True)


def verify(folder):
    path = Path(folder)
    require(json.loads((path / "request.json").read_bytes()) == REQUEST, "changed request")
    rows = replay()
    require(same(rows, json.loads((path / "choices.json").read_bytes())), "changed choices")
    return dict(reproduced=len(rows), restarted=True)


if __name__ == "__main__":
    worker(Path(sys.argv[1]), sys.argv[2] == "restart")
