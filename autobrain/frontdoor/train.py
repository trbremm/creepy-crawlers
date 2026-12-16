"""Train a small character-level model to turn a plain request into the pulse genome (or refuse).

    python autobrain/frontdoor/train.py [--seeds 0 1 2]   -> autobrain/out/frontdoor_results.json

Answers: beat 4, 6, ..., 16 ticks, or refuse. The answer fills gene()'s genome template (volumes/genome.py), so every
output is well-formed; the judges are `cue vet -d '#Genome'` and the grower's own beat check."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import genome as G   # noqa: E402

CLASSES = list(range(4, 17, 2)) + [None]
CHARS = " abcdefghijklmnopqrstuvwxyz0123456789.,!?-'=:"


def enc(s, L=64):
    ids = [CHARS.index(c) + 1 if c in CHARS else len(CHARS) + 1 for c in s.lower()[:L]]
    return ids + [0] * (L - len(ids))


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(len(CHARS) + 2, 32, padding_idx=0)
        self.gru = nn.GRU(32, 128, batch_first=True, bidirectional=True)
        self.out = nn.Linear(256, len(CLASSES))

    def forward(self, x):
        h, _ = self.gru(self.emb(x))
        mask = (x > 0).unsqueeze(-1)
        return self.out((h * mask).sum(1) / mask.sum(1).clamp(min=1))


def genome_for(target):
    g = G.gene("flash every 8 ticks")
    g["target"] = target
    return g


def judge(target, cue):
    """vet the genome, then grow it and check the beat (the grower's own check)"""
    g = genome_for(target)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(g, f)
    vet = subprocess.run([cue, "vet", "-d", "#Genome", str(ROOT/"autobrain/dna/schema.cue"), f.name],
                         capture_output=True).returncode == 0 if cue else None
    rec, d, _ = G.develop(g)
    return dict(vet=vet, grew=rec["winner"]["passed"], cells=rec["winner"]["cells"])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--seeds", type=int, nargs="*", default=[0, 1, 2])
    a.add_argument("--cue", default=None)
    a.add_argument("--steps", type=int, default=1500)
    a = a.parse_args()
    torch.set_num_threads(2)
    held = json.loads((ROOT/"autobrain/frontdoor/heldout.json").read_text())["items"]
    seen = {s.lower().strip() for s, _ in held}
    train = [x for x in json.loads((ROOT/"autobrain/out/frontdoor_train.json").read_text())["items"]
             if x[0].lower().strip() not in seen]
    X = torch.tensor([enc(s) for s, _ in train])
    Y = torch.tensor([CLASSES.index(t) for _, t in train])
    Xh = torch.tensor([enc(s) for s, _ in held])
    results = dict(train_size=len(train), removed_overlap=20000 - len(train), seeds={})
    for seed in a.seeds:
        torch.manual_seed(seed)
        net = Net()
        opt = torch.optim.Adam(net.parameters(), 3e-3)
        for step in range(a.steps):
            idx = torch.randint(0, len(X), (128,))
            loss = nn.functional.cross_entropy(net(X[idx]), Y[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            tr = (net(X[:4000]).argmax(1) == Y[:4000]).float().mean().item()
            ph = [CLASSES[i] for i in net(Xh).argmax(1).tolist()]
        rows = [dict(request=s, want=t, got=p, right=p == t) for (s, t), p in zip(held, ph)]
        beats = sum(r["right"] for r in rows if r["want"] is not None)
        refs = sum(r["right"] for r in rows if r["want"] is None)
        results["seeds"][seed] = dict(train_acc=round(tr, 4), beats_right=beats, refusals_right=refs, rows=rows)
        print(f"seed {seed}: train {tr:.3f}  held-out beats {beats}/35  refusals {refs}/15")
        for r in rows:
            if not r["right"]:
                print(f"    miss: {r['request']!r:52} want {r['want']} got {r['got']}")
    accepted = sorted({r["got"] for s in results["seeds"].values() for r in s["rows"] if r["got"] is not None})
    results["judged"] = {t: judge(t, a.cue) for t in accepted}
    print("every accepted beat, judged:", results["judged"])
    (ROOT/"autobrain/out/frontdoor_results.json").write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main()
