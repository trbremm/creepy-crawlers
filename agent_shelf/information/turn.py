"""Learn a line selector from frozen Smol attention. No string matching at gaze."""
from itertools import permutations, product
from pathlib import Path
import json
import sys
import numpy as np
import organ as o
from organ_focus import read_middle

ROOT = o.HOME / "turn1"
TEST = [tuple(s.split("/")) for s in (
    "E/I/O b/d/y salt/lime/pear river/stone/cloud mippo/tavik/zulon "
    "red_tail/blue_tail/gold_tail star_one/star_two/star_three leaf/leaf_tip/root_tip").split()]
ORDERS = list(permutations(range(3)))
TREE = json.loads((o.ORGAN / "frozen.json").read_text())["pair"]


def cues(groups):
    return [o.scene(order, (0,0,0), t) for g in groups for order in permutations(g) for t in range(3)]


def probes(groups):
    return [o.scene(order, (1,b,c)) for g in groups for order in permutations(g)
            for b,c in product(range(2), repeat=2)]


def mask(prompt):
    *lines, question = prompt.splitlines()
    return "".join(line.rsplit(" ", 1)[0] + " 0\n" for line in lines) + question + "\n"


def rotate(prompt, index):
    """Move a line, including its value, by a cyclic shift. Re-query the new middle."""
    lines = prompt.splitlines()[:3]
    rows = [lines[(index+i)%3] for i in (-1, 0, 1)]
    return "\n".join(rows) + "\n>>> print(" + rows[1].split()[1] + ")\n"


def spans(prompt, offsets):
    start = 0
    out = []
    for line in prompt.splitlines(True):
        if len(out) == 3:
            l, r = line.index("(")+1, line.index(")")
        else:
            l, r = len(">>> "), line.index(" =")
        ids = [i for i,(a,b) in enumerate(offsets) if b > a and a < start+r and b > start+l]
        assert ids
        out.append(ids)
        start += len(line)
    return out


def features(attn, ids):
    # [layer, head, query, key]. Each head casts one soft vote.
    q = attn[:, :, ids[3], :]
    mass = np.stack([q[..., s].mean(-1) for s in ids[:3]], axis=-1)
    votes = mass / np.maximum(mass.sum(-1, keepdims=True), 1e-30)
    return votes.mean(axis=2).reshape(-1, 3)


def fit(x):
    assert x.shape == (18, 270, 3)
    y = np.arange(18) % 3
    correct = np.eye(3, dtype=bool)[y, None, :]
    margin = (x * correct).sum(-1) - np.where(correct, -1, x).max(-1)
    return np.argsort(-margin.min(0), kind="stable")[:9].tolist()


def aim(x, heads):
    return int(np.argmax(x[heads].mean(0)))


def respond(prompt, cue_bank, score, heads):
    index = aim(cue_bank[mask(prompt)], heads)
    return index, read_middle(rotate(prompt, index), score, TREE)


def collect(root, *, fresh_only=None):
    import torch
    sys.path.insert(0, str(o.HOME.parent / "dish"))
    from ring import Ring
    root.mkdir()
    reader = Ring()
    tok = reader.tok
    digits = [tok.encode(str(i), add_special_tokens=False) for i in (0,1)]
    assert all(len(d) == 1 for d in digits)
    manifest = dict(device=reader.device, torch=torch.__version__, model="SmolLM2-135M")
    with torch.inference_mode():
        batches = ([("school", [o.ABC]), ("fresh", TEST)] if fresh_only is None
                   else [("fresh", fresh_only)])
        for label, groups in batches:
            cp, pp = cues(groups), probes(groups)
            assert len(set(cp+pp)) == 42*len(groups)
            votes, lengths, scores = [], [], []
            for prompts, cue in [(cp, True), (pp, False)]:
                for start in range(0, len(prompts), 16):
                    batch = prompts[start:start+16]
                    data = tok(batch, padding=True, return_offsets_mapping=True, return_tensors="pt")
                    offsets = data.pop("offset_mapping").tolist()
                    data = data.to(reader.device)
                    pos = (data.attention_mask.cumsum(-1)-1).clamp_min(0)
                    out = reader.net(**data, position_ids=pos, use_cache=False,
                                     output_attentions=cue, logits_to_keep=1)
                    if cue:
                        maps = torch.stack(out.attentions).cpu().numpy()
                        for i, p in enumerate(batch):
                            ids = spans(p, offsets[i])
                            votes.append(features(maps[:, i], ids))
                            lengths.append(list(map(len, ids)))
                    else:
                        logits = out.logits[:, -1].float()
                        scores.extend((logits[:, digits[1][0]] - logits[:, digits[0][0]]).tolist())
                    del out
            np.savez_compressed(root / label, cues=cp, probes=pp, votes=votes, lengths=lengths, scores=scores)
            if label == "school":
                manifest["heads"] = fit(np.array(votes))
                manifest["reader"] = TREE
                (root / "frozen.json").write_text(json.dumps(manifest, indent=2))
                print(manifest, flush=True)


def load(root, label, groups=None):
    if groups is None:
        groups = [o.ABC] if label == "school" else TEST
    with np.load(root / (label + ".npz")) as z:
        assert list(z["cues"]) == cues(groups) and list(z["probes"]) == probes(groups)
        return (dict(zip(z["cues"], z["votes"])), dict(zip(z["probes"], z["scores"])),
                dict(zip(z["cues"], z["lengths"])))


def evaluate(root, label):
    heads = json.loads((root / "frozen.json").read_text())["heads"]
    bank, scores, lens = load(root, label)
    totals = {}
    groups = [o.ABC] if label == "school" else TEST
    for g in groups:
        gaze = {}
        hits = 0
        for perm in ORDERS:
            names = tuple(g[i] for i in perm)
            for t in range(3):
                cue = o.scene(names, (0,0,0), t)
                pick = aim(bank[cue], heads)
                gaze[perm, t] = pick
                modes = dict(middle=1, all=aim(bank[cue], slice(None)), learned=pick,
                             shifted=(pick+1)%3, oracle=t)
                for k, j in modes.items():
                    tally = totals.setdefault(k, np.zeros(7, dtype=int))
                    tally[0] += int(j == t)
                    for values in o.CUBE:
                        bits = tuple(values[i] for i in perm)
                        p = o.scene(names, bits, t)
                        y = read_middle(rotate(p, j), scores.__getitem__, TREE)
                        if k == "learned":
                            assert respond(p, bank, scores.__getitem__, heads) == (j, y)
                            hits += int(y == bits[t])
                        ok = y == bits[t]
                        tally[1] += ok
                        tally[2] += ok and bits[1] != bits[t]
                        tally[3] += ok and j == t
                        tally[4+t] += ok
        cycles = sum(all(gaze[perm, t] == t for t in range(3)) for perm in ORDERS)
        swaps = []
        for (perm, t), j in gaze.items():
            for u in range(3):
                if u == t:
                    continue
                other = list(perm)
                other[t], other[u] = other[u], other[t]
                if perm < tuple(other):
                    swaps.append(j == t and gaze[tuple(other), u] == u)
        lengths = [int(lens[o.scene(g, (0,0,0), t)][3]) for t in range(3)]
        print("/".join(g), lengths, "aim", sum(j==t for (_,t),j in gaze.items()),
              "cycles", cycles, "swaps", sum(swaps), "hits", hits,
              "gaze", "".join(str(j+1) for j in gaze.values()))
    print(label, "aim, bits, bits when target differs from middle, correct aim AND bit, by slot")
    for mode, counts in totals.items():
        print(mode, counts.tolist())
    return totals


def trace(names, bits, root=ROOT):
    """Keep the assignments fixed and cycle only the question."""
    bank, scores, _ = load(root, "fresh")
    heads = json.loads((root / "frozen.json").read_text())["heads"]
    if len(bits) != 3 or set(bits) - set("01") or o.scene(names, (0,0,0)) not in bank:
        raise ValueError("Choose one fresh triple in any order and three binary digits")
    print("Assignments", *zip(names, bits))
    for t in range(3):
        p = o.scene(names, bits, t)
        used = []
        def score(q):
            used.append(scores[q])
            return used[-1]
        j, answer = respond(p, bank, score, heads)
        votes = bank[mask(p)][heads].mean(0)
        low, high = used
        print(p.splitlines()[-1], "votes", votes.round(4), "line", j+1,
              "change", round(high-low, 5), "answer", answer, "expected", bits[t])


if __name__ == "__main__":
    if sys.argv[1:2] == ["collect"]:
        collect(Path(sys.argv[2]) if len(sys.argv)>2 else ROOT)
    elif sys.argv[1:2] == ["trace"]:
        trace(tuple(sys.argv[2:5]), sys.argv[5])
    else:
        root = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
        for lab in ("school", "fresh"):
            evaluate(root, lab)
