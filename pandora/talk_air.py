"""Yin and Yang with grown talking organs on an open floor twin: relay, shared air, air + own voice.

Thread "See if interference makes the Spheros invent language" (claude:n0rrc6, 2026-12-16).
Mendel grows the organ (mendel/talk.py) onto each founder (mendel/partners.py). The living
volumes choose every sound and every roll; the host only transports and judges feeding from where
the bodies went.
Every run happens in a node process with no network and counts attempted connections.
No steer: the host sends each creature's own roll intent; the organ's want ring is a motor field
inside the creature whose arrow adds to the founder's own (cut it with noWant).
"""
import json
import math
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from mendel import talk as mendel
from .roam import ROOT, digest, save, load

GOAL = "I want to see if interference will force them to create language"
FILES = ["pandora/talk_air.mjs", "volumes/talk.mjs", "volumes/effort.mjs", "volumes/yang.mjs",
         "volumes/hypercloud.mjs", "volumes/curious.mjs", "volumes/seams.mjs", "volumes/resistance.mjs",
         "volumes/critical_stream.mjs", "docs/sphero/twin.mjs", "docs/memory/engine.js", "docs/frankenbolt/tissue.mjs"]
ARMS = {"relay": ("relay", False), "air": ("air", False), "air_own_voice": ("air", True)}
SEEDS = [1, 2, 3]
ROUNDS, EVAL, SHORT = 80000, 2000, 1500

WORKER = """
import net from 'node:net';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline')};
const {run}=await import('./pandora/talk_air.mjs');
let input='';for await(const c of process.stdin)input+=c;
const q=JSON.parse(input);
const out=run(q.boards,q.opts);
if(attempts)throw Error('network');
process.stdout.write(JSON.stringify({...out,attempts}));
"""


def node(boards, **opts):
    cmd = ["node", "--permission", *["--allow-fs-read=" + f for f in FILES], "--input-type=module", "-e", WORKER]
    data = json.dumps(dict(boards=boards, opts=opts), allow_nan=False)
    out = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=data.encode()))
    assert out["attempts"] == 0
    return out


def boards(seed, own_copy):
    cards = [mendel.write("spark", seed=2 * seed - 1, own_copy=own_copy), mendel.write("yang", seed=2 * seed, own_copy=own_copy)]
    return cards, [mendel.grow(c) for c in cards]


def mi(xs, ys):
    n = len(xs); px, py, pxy = Counter(xs), Counter(ys), Counter(zip(xs, ys))
    return sum(c / n * math.log2(c * n / (px[x] * py[y])) for (x, y), c in pxy.items())


def score(t):
    n = t["rounds"]
    return dict(rounds=n, fed=[round(f / n, 4) for f in t["fed"]],
                # Yin senses the light, Yang the warmth. Speaking: own sense -> own sounds.
                speaks=[round(mi(t["eyes"][i], t["says"][i]), 3) for i in (0, 1)],
                # Hearing: what the partner sensed -> own heading want.
                hears=[round(mi(t["eyes"][1 - i], [str(w) for w in t["wants"][i]]), 3) for i in (0, 1)])


def trial(arm, seed):
    channel, own = ARMS[arm]
    cards, b = boards(seed, own)
    # disconnection and restart: a short life saved and rebuilt mid-way must match an uninterrupted one
    whole = node(b, seed=seed, channel=channel, rounds=SHORT)
    split = node(b, seed=seed, channel=channel, rounds=SHORT, restartAt=SHORT // 2)
    if whole["final"] != split["final"]:
        raise ValueError("restart changed the life")
    life = node(b, seed=seed, channel=channel, rounds=ROUNDS)
    state = life["state"]
    out = dict(arm=arm, seed=seed, genomes=cards, curve=life["curve"], learned=life["learned"],
               restart=dict(rounds=SHORT, at=SHORT // 2, final=whole["final"], checkpoint=split["checkpoint"]),
               trained=life["final"])
    for name, extra in [("live", {}), ("cut", dict(cut="deaf")), ("shuffle", dict(cut="shuffle")), ("no_want", dict(noWant=True))] + (
            [("no_own_copy", dict(noCopy=True))] if own else []):
        ev = node(b, seed=seed + 1000, channel=channel, rounds=EVAL, eval=EVAL, saved=state, freeze=True, **extra)
        out[name] = score(ev["tally"])
        if name == "live":
            out["vocabulary"] = [dict(Counter(zip(ev["tally"]["eyes"][i], ev["tally"]["says"][i])).most_common(8)) and
                                 {f"{e}:{s}": c for (e, s), c in Counter(zip(ev["tally"]["eyes"][i], ev["tally"]["says"][i])).most_common(8)}
                                 for i in (0, 1)]
    return out


def study(request, folder, verify=False):
    if request != GOAL:
        raise ValueError("Different request")
    folder = Path(folder)
    if not verify:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, value):
        path = folder / (name + ".json")
        if verify:
            if load(path) != value:
                raise ValueError("Replay mismatch " + name)
        else:
            save(path, value)
    record("request", dict(request=request, operation="pandora/talk_air.py", body="Frankenbolt", hardware=False,
                           seeds=SEEDS, arms=list(ARMS), rounds=ROUNDS, eval=EVAL,
                           source=digest([(ROOT / f).read_text(encoding="utf-8-sig") for f in FILES + ["pandora/talk_air.py", "mendel/talk.py", "mendel/partners.py"]])))
    jobs = [(a, s) for a in ARMS for s in SEEDS]
    with ThreadPoolExecutor(max_workers=4) as pool:
        trials = list(pool.map(lambda j: trial(*j), jobs))
    record("trials", trials)
    result = {}
    for arm in ARMS:
        rows = [t for t in trials if t["arm"] == arm]
        result[arm] = dict(
            both_fed_95=sum(min(t["live"]["fed"]) >= .95 for t in rows), seeds=len(rows),
            fed=[t["live"]["fed"] for t in rows], worse_median=median(min(t["live"]["fed"]) for t in rows),
            speaks=[t["live"]["speaks"] for t in rows], hears=[t["live"]["hears"] for t in rows],
            cut=[t["cut"]["fed"] for t in rows], shuffle=[t["shuffle"]["fed"] for t in rows],
            no_want=[t["no_want"]["fed"] for t in rows],
            **({"no_own_copy": [t["no_own_copy"]["fed"] for t in rows]} if arm == "air_own_voice" else {}))
    record("results", result)
    return result


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(load(Path(folder) / "request.json")["request"], folder, True)
