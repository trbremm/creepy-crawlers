"""Read two English clauses into receptors and signed motor orientations."""
from pathlib import Path
import itertools as it
import sys
import json
import re
import numpy as np

ROOT = Path(__file__).resolve().with_name("scribe1")
SENSE = ["food", "hunter"]
ACTION = ["toward", "left", "away", "right"]
TEMPLATES = [
    ["Move toward the {}", "Go left of the {}", "Move away from the {}", "Go right of the {}"],
    ["Approach the {}", "Turn left relative to the {}", "Avoid the {}", "Turn right relative to the {}"],
    ["Head toward the {}", "Steer left of the {}", "Head away from the {}", "Steer right of the {}"],
    ["Seek the {}", "Pass the {} on the left", "Flee the {}", "Pass the {} on the right"],
]
CASES = list(it.product(range(4), range(2), range(4), range(4)))


def example(case):
    style, first, food, hunter = case
    genes = [(s, (food, hunter)[s]) for s in (first, 1-first)]
    return [TEMPLATES[style][a].format(SENSE[s]) for s,a in genes], genes


def prompt(parts):
    return "Crawler instructions: " + ". ".join(parts) + ".\nGenome:"


def views(case):
    parts, _ = example(case)
    yield prompt(parts)
    for i in range(2):
        blank = parts.copy()
        blank[i] = "Wait"
        yield prompt(blank)
        yield prompt([parts[i]])


def encode(texts):
    import torch
    sys.path.insert(0, str(ROOT.parent.parent / "dish"))
    from ring import Ring
    reader = Ring()

    chunks = []
    with torch.inference_mode():
        for j in range(0, len(texts), 16):
            data = reader.tok(texts[j:j+16], padding=True, return_tensors="pt").to(reader.device)
            pos = (data.attention_mask.cumsum(-1)-1).clamp_min(0)
            out = reader.net(**data, position_ids=pos, use_cache=False,
                             output_hidden_states=True, logits_to_keep=1)
            chunks.append(out.hidden_states[12][:,-1].cpu().numpy())
    return np.vstack(chunks), reader.device


def collect(root):
    texts = sorted(set(it.chain.from_iterable(map(views, CASES))))
    states, device = encode(texts)
    with (root / "responses.npz").open("xb") as f:
        np.savez_compressed(f, prompts=texts, states=states, device=device)
    print(len(texts), device)


if __name__ == "__main__" and sys.argv[1:2] == ["collect"]:
    root = Path(sys.argv[2])
    root.mkdir(exist_ok=True)
    collect(root)


def fit(x, y, train):
    # Unit vectors, ridge in the sample space. Two categorical outputs.
    x = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
    z = x[train]
    labels = np.hstack([np.eye(k)[y[train, j]] for j,k in enumerate((2,4))])
    weights = np.linalg.solve(z @ z.T + .001*np.eye(len(z)), labels)
    scores = x @ z.T @ weights
    return np.stack([scores[:,:2].argmax(1), scores[:,2:].argmax(1)], axis=1), z.T @ weights


def replay(root, save=False):
    with np.load(root / "responses.npz") as a:
        bank = dict(zip(a["prompts"], a["states"].astype(float)))
    assert set(bank) == set(it.chain.from_iterable(map(views, CASES)))
    x = np.array([[bank[p] for p in views(c)] for c in CASES])
    y = np.array([example(c)[1] for c in CASES])
    style, order, f, h = np.array(CASES).T
    novel = (f ^ h) == 1
    train = (style < 2) & ~novel
    words = [re.findall("[a-z]+", prompt(example(c)[0]).lower()) for c in CASES]
    vocab = sorted(set(it.chain.from_iterable(words)))
    bag = np.array([[row.count(w) for w in vocab] for row in words])
    shuffle = np.arange(len(x))
    rng = np.random.default_rng(9701)
    for subset in (train, novel & (style < 2), style >= 2):
        idx = np.flatnonzero(subset)
        shuffle[idx] = rng.permutation(idx)
    rows = [dict(case=c, request=prompt(example(c)[0]), goal=example(c)[1], written={})
            for c in CASES]
    weights = {}
    for mode in ("words", "raw", "shuffled", "matched", "alone"):
        pred = []
        for i in range(2):
            ref = x[:,1+2*i]
            inputs = {"words":bag, "raw":x[:,0], "shuffled":x[:,0]-ref[shuffle],
                      "matched":x[:,0]-ref, "alone":x[:,2+2*i]}
            p, w = fit(inputs[mode], y[:,i], train)
            weights[mode+str(i)] = w
            pred.append(p)
        out = np.stack(pred, axis=1)
        for r,v in zip(rows,out.tolist()):
            r["written"][mode] = v
        ok = (out == y)
        exact = ok.all((1,2))
        for label, mask in (("familiar",novel & (style<2)), ("fresh",novel & (style>=2)),
                            ("grid",style>=2)):
            print(mode, label, mask.sum(), exact[mask].sum(), "by order",
                  [int(exact[mask & (order==i)].sum()) for i in range(2)],
                  "field misses by slot", (~ok[mask]).sum(0).tolist())
        # Fresh wording only. Reverse order, exchange receptors, or change one action.
        results = []
        for s,u,v in it.product((2,3),range(4),range(4)):
            a,b = (s,0,u,v),(s,1,u,v)
            results.append((exact[CASES.index(a)] and exact[CASES.index(b)],
                            exact[CASES.index(a)] and exact[CASES.index((s,1,v,u))]))
        edits = []
        for j,(s,o,u,v) in enumerate(CASES):
            if s<2:
                continue
            for sense in (0,1):
                k = CASES.index((s,o,(u+(sense==0))%4,(v+(sense==1))%4))
                slot = int(o==sense)
                edits.append((np.array_equal(out[j,slot],out[k,slot]),exact[j] and exact[k]))
        print("order/target swaps both correct",np.sum(results,0),
              "edits stable/both correct",np.sum(edits,0))
    if save:
        with (root/"writes.json").open("x") as dest:
            json.dump(rows,dest,indent=1)
        with (root/"weights.npz").open("xb") as dest:
            np.savez_compressed(dest,**weights)
    else:
        assert json.loads(json.dumps(rows)) == json.loads((root/"writes.json").read_text())


def write(root, first, second, last=False):
    parts = [s.strip().rstrip(".") for s in (first,second)]
    if not all(0 < len(s) <= 120 for s in parts):
        raise ValueError("Supply two short clauses, one per organ")
    root.mkdir()
    texts = [prompt(parts), prompt(["Wait",parts[1]]), prompt([parts[0],"Wait"])]
    if last:
        texts.extend([prompt(parts[::-1]), prompt([parts[1],"Wait"])])
    states, _ = encode(texts)
    genes = []
    with np.load(ROOT / "weights.npz") as w:
        for i in range(2):
            diff = states[0].astype(float) - states[i+1]
            if last and i==0:
                diff = states[3].astype(float) - states[4]
            score = diff @ w["matched"+str(1 if last else i)]
            gene = [int(score[:2].argmax()),int(score[2:].argmax())]
            genes.append(gene)
            print(parts[i], "->", SENSE[gene[0]], ACTION[gene[1]])
    (root/"request.json").write_text(json.dumps(dict(request=texts[0],genes=genes,last=last)))


if __name__ == "__main__" and sys.argv[1:2] in (["write"], ["last"]):
    write(Path(sys.argv[2]), *sys.argv[3:], last=sys.argv[1]=="last")
elif __name__ == "__main__" and sys.argv[1:2] != ["collect"]:
    replay(Path(sys.argv[2]) if len(sys.argv)>2 else ROOT, sys.argv[1:2] == ["fit"])



