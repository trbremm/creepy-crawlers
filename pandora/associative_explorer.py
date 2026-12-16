"""Offline role-based search on matched Horizon recipe measurements."""
import gzip
import json
from pathlib import Path
from random import Random
import numpy as np
from mendel.plastic_search import grow
from volumes.plastic_search import Surface

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "associative-explorer"
HOME = ROOT / "frankenbolt-horizon"
TASKS = ("motion", "memory")
ARMS = ("random", "score", "plastic", "relational", "associative", "combined",
        "scrambled", "transfer", "no_recall", "one_step", "scrambled_relation")
ROLES = np.eye(6)


def read(path):
    return json.loads(path.read_bytes())


def reserved(p):
    return p[1] != 0 and sum(p) % 4 == 0


def menu(world, rng, training=False):
    """Only four scores are visible when the search cue is formed."""
    while True:
        parents = [(i, 0) for i in [0] + rng.sample(range(1, len(world)), 2)]
        parents.sort(key=lambda p: sum(world[p][:2]))
        cols = rng.sample(range(1, world.shape[1]), 2)
        edits = [(i, j) for i, _ in parents for j in cols]
        if not training or (not reserved(edits[0]) and sum(map(reserved, edits)) <= 3):
            break
    best, second, third = [world[p][:2] for p in parents]
    bits = [int(x) for v in (second, third) for x in v < best]
    bits.append(int(sum(world[edits[0]][:2]) < sum(best)))
    # Distributed cue, disjoint from the six successor channels.
    cue = np.r_[1., np.array(bits)*2-1, np.zeros(6)] / np.sqrt(6)
    return parents, edits, bits, cue


def address(bits, role):
    k = (role//2 - 1)*2
    return (0 if role < 2 else 1 + 2*bits[k] + bits[k+1], bits[-1], role%2)


def train(task, line):
    worlds = np.array(read(HOME / "transfer" / f"trace-{task}.json")["table"][:4])
    card = read(HOME / "plastic-search/genome.json")[task][line]
    body = Surface(grow(card))
    rng = Random(88000 + line)
    count = np.zeros(worlds.shape[1:3])
    total = np.zeros_like(count)
    credit = np.zeros((5, 2, 2))
    hits = np.zeros_like(credit)
    links = np.zeros((6, 12))
    history = []
    for n in range(32):
        world = worlds[n%4]
        parents, edits, bits, cue = menu(world, rng, True)
        roles = [0] + rng.sample([k for k in range(1, 6) if not reserved(edits[k])], 2)
        path = parents + [edits[k] for k in roles]
        assert len(set(path)) == 6 and not any(map(reserved, path))
        load = body.load(world, path)
        body.push(load)
        total += load.reshape(count.shape)
        for p in path:
            count[p] += 1
        base = world[parents[0]][:2].mean()
        for k in roles:
            a = address(bits, k)
            credit[a] += np.tanh(4*(base - world[edits[k]][:2].mean()) / max(base, 1e-12))
            hits[a] += 1
        order = sorted(roles, key=lambda k: sum(world[edits[k]][:2]))
        # Delta-rule rehearsal as in recall_chain, here over abstract edit roles.
        trace = cue
        for k in order:
            links += .25 * np.outer(ROLES[k] - links @ trace, trace)
            trace = np.r_[np.zeros(6), ROLES[k]]
        history.append(dict(path=path, order=order, bits=bits))
    return dict(card=card, rest=body.tissue.rest.tolist(), count=count.tolist(),
                score=(total/np.maximum(count, 1)).tolist(), history=history,
                credit=(credit/np.maximum(hits, 1)).tolist(), links=links.tolist())


def restore(state):
    body = Surface(grow(state["card"]))
    body.deform(np.array(state["rest"]))
    return dict(plastic=np.log(body.aperture), **{k: np.array(state[k])
                for k in ("score", "credit", "links", "count")})


def unit(x):
    return x/max(np.linalg.norm(x), 1e-12)


def search(world, state, foreign, seed, line):
    rng = Random(seed)
    parents, edits, bits, cue = menu(world, rng)
    jitter = -np.log(-np.log([[rng.random() for _ in edits] for _ in range(2)]))
    shift = 1 + line%5
    plastic = np.array([state["plastic"][p] for p in edits])
    score = 2.8*np.array([state["score"][p] for p in edits])
    out = {}
    for arm in ARMS:
        brain = foreign if arm == "transfer" else state
        links = brain["links"]
        if arm == "scrambled":
            links = np.roll(links, shift, axis=0)
        first = unit(links @ cue)
        second = unit(links[:, 6:] @ first)
        rel = np.array([brain["credit"][address(bits,k)] for k in range(6)])
        if arm == "scrambled_relation":
            rel = np.roll(rel, shift)
        weights = np.zeros_like(jitter)
        if arm == "score":
            weights += score
        if arm == "plastic" or arm in ARMS[5:]:
            weights += plastic
        if arm == "relational" or arm in ARMS[5:]:
            weights += 2.8*rel
        if arm == "associative" or (arm in ARMS[5:] and arm != "no_recall"):
            weights += np.stack([first, first if arm == "one_step" else second])
        roles = [0]
        for v in weights + jitter:
            v[roles] = -np.inf
            roles.append(int(v.argmax()))
        path = parents + [edits[k] for k in roles]
        assert len(set(path)) == 6
        chosen = [min(range(n), key=lambda k: sum(world[path[k]][:2])) for n in (4,5,6)]
        out[arm] = dict(path=path, chosen=chosen, roles=roles)
    return out


def evaluate(row, state, exam):
    path = row["path"]
    y = np.array([exam[:,i,j] for i,j in path])
    k = row["chosen"][-1]
    win = path[k]
    rejected = win[0] != path[0][0] and k >= 4
    unseen = [state["count"][p] == 0 for p in path]
    return np.stack([y[i] for i in row["chosen"]] + [y.min(axis=0),
        y[k]-y.min(axis=0), y[k] > y.min(axis=0)+1e-10,
        np.full(len(exam),rejected), rejected & (y[k] < y[0]),
        np.full(len(exam),any(unseen[3:])), np.full(len(exam),unseen[k]),
        np.full(len(exam),reserved(win)), y[:5].min(axis=0),
        rejected & (y[k] < y[row["chosen"][0]])],axis=1)


METRICS = "four five six best gap miss rejected_win beats_parent unseen_tried unseen_win reserved_win best_five beats_four_rejected".split()


def run():
    states = {task:[train(task,n) for n in range(8)] for task in TASKS}
    file = OUT / "frozen.json"
    file.write_text(json.dumps(states))
    saved = read(file)
    results = {}
    with gzip.open(OUT/"panels.jsonl.gz","wt") as stream:
        for task, other in zip(TASKS, reversed(TASKS)):
            table = np.array(read(OUT/f"{task}.json")["table"])
            exam = table[4:,:,:,:2].mean(axis=-1)*30
            rows = []
            for n in range(8):
                copies = [(restore(s[task][n]), restore(s[other][n])) for s in (states,saved)]
                for i,world in enumerate(table[:4]):
                    for draw in range(16):
                        seed = 910000+n*1000+i*100+draw
                        a,b = [search(world,*pair,seed,n) for pair in copies]
                        assert a == b
                        print(json.dumps(dict(task=task,line=n,design=i,seed=seed,arms=a)),file=stream)
                        rows.append([evaluate(a[k],copies[0][0],exam) for k in ARMS])
            data = np.array(rows).reshape(8,4,16,len(ARMS),12,len(METRICS))
            assert np.ptp(data[...,0],axis=3).max() == 0
            summary = {}
            for j,k in enumerate(ARMS):
                v = data[:,:,:,j]
                summary[k] = dict(zip(METRICS,v.mean(axis=(0,1,2,3)).tolist()))
                summary[k]["exam"] = v[...,2].mean(axis=(0,1,2)).tolist()
                summary[k]["design"] = v[...,2].mean(axis=(0,2,3)).tolist()
                summary[k]["history"] = v[...,2].mean(axis=(1,2,3)).tolist()
                print(task,k,*np.round(v.mean(axis=(0,1,2,3)),4))
            results[task] = summary
    (OUT/"results.json").write_text(json.dumps(results,indent=2))


if __name__ == "__main__":
    run()
