"""Genome organ grafted onto a frozen GPT-2: streams, organs, write port, scoring.

The model is never trained here. GPT2_DIR points at a folder with GPT-2 small
(config.json, pytorch_model.bin, vocab.json, merges.txt); see README.md.
"""
import math
import os
import random

import numpy as np
import torch

GPT2_DIR = os.environ.get("GPT2_DIR", os.path.expanduser("~/models/gpt2"))
LN2 = math.log(2)

# (base, accent) word pairs; every word is one GPT-2 token with its leading space.
CALIB = [("la", "da"), ("red", "blue"), ("cat", "dog"), ("yes", "no"), ("one", "two"),
         ("up", "down"), ("left", "right"), ("day", "night"), ("x", "y"), ("in", "out")]
DEV = [("tick", "boom"), ("a", "b"), ("sun", "moon"), ("hot", "cold"), ("step", "jump")]
TEST = [("zip", "bang"), ("black", "white"), ("0", "1"), ("north", "south"), ("small", "big"),
        ("walk", "run"), ("tea", "coffee"), ("open", "close"), ("east", "west"), ("soft", "loud")]


def load():
    """Tokenizer and the frozen model (plain forward pass, graft/gpt2.py)."""
    from transformers import GPT2Tokenizer
    from gpt2 import GPT2
    return GPT2Tokenizer.from_pretrained(GPT2_DIR), GPT2(GPT2_DIR)


def ids_of(tok, pair):
    out = []
    for w in pair:
        i = tok.encode(" " + w)
        assert len(i) == 1, w
        out.append(i[0])
    return tuple(out)


def stream(d, n, phase=0):
    """0/1 list: 1 = accent. Accents where (t + phase) % d == d - 1."""
    return [int((t + phase) % d == d - 1) for t in range(n)]


def length_for(d, cycles=5, cap=1000):
    return min(cap, max(24, d * cycles + 2))


# ---------------------------------------------------------------- organs
class Rings:
    """Two rings of p and q cells, one spark each (vernier/, L142).

    Each token moves both sparks one cell. An event (accent) latches where each spark
    stands (the entries) and sends both back to the head. The lag is found the way the
    moire door is: walk back from now and stop at the first place where both rings agree
    with their entries (newest match first, L124). Covers periods up to p*q with p+q cells.
    """

    def __init__(self, p, q, scramble=None):
        self.p, self.q, self.cells, self.scramble = p, q, p + q, scramble
        self.reset()

    def reset(self):
        self.a = self.b = 0
        self.ea = self.eb = None
        self.seen = False

    def hear(self, event):
        """Returns (now, lag): now = 1 if an event is due next; lag = the period held, or None."""
        if event:
            if self.seen:
                self.ea, self.eb = (self.a + 1) % self.p, (self.b + 1) % self.q
                if self.scramble:
                    self.ea, self.eb = self.scramble[0][self.ea], self.scramble[1][self.eb]
            self.seen = True
            self.a = self.b = 0
        else:
            self.a, self.b = (self.a + 1) % self.p, (self.b + 1) % self.q
        if self.ea is None:
            return 0, None
        lag = next(k for k in range(1, self.p * self.q + 1)
                   if k % self.p == self.ea and k % self.q == self.eb)
        now = int((self.a + 1) % self.p == self.ea and (self.b + 1) % self.q == self.eb)
        return now, lag


class Counter:
    """Plain resetting counter with `size` cells (the control L142 asks for)."""

    def __init__(self, size):
        self.size = self.cells = size
        self.reset()

    def reset(self):
        self.c, self.e, self.seen = 0, None, False

    def hear(self, event):
        if event:
            if self.seen:
                self.e = self.c + 1
            self.seen = True
            self.c = 0
        else:
            self.c = min(self.c + 1, self.size - 1)
        if self.e is None:
            return 0, None
        return int(self.c + 1 == self.e), self.e


def run_organ(organ, events):
    """Lists (now, lag) per position for a 0/1 event list."""
    organ.reset()
    out = [organ.hear(e) for e in events]
    return [o[0] for o in out], [o[1] for o in out]


def oracle(accents):
    return [int(t + 1 < len(accents) and accents[t + 1]) for t in range(len(accents))]


# ---------------------------------------------------------------- ports
def value_add(gate, vec, scale=1.0):
    """Value port: gate (B, T) of 0/1 times one direction, for GPT2.forward(add={layer: ...})."""
    return gate[..., None] * vec * scale


def look_back(lags, T, beta, gate=None):
    """Index port: at each position t add beta to the score of looking at t + 1 - lag[t]
    (the token one period before the one about to come). lags: list of ints or None per position.
    gate: optional 0/1 list; where 0 nothing is added."""
    m = torch.zeros(T, T)
    for t, lag in enumerate(lags):
        if lag and (gate is None or gate[t]) and 0 <= t + 1 - lag <= t:
            m[t, t + 1 - lag] = beta
    return m


def tokens(accents, pair_ids):
    return [pair_ids[a] for a in accents]


def score(logits, ids, accents, pair_ids, start):
    """Bits of surprise of the true next token, split by whether it is an accent.
    Positions t >= start predict token t+1. Also whole-cycle exactness."""
    lp = torch.log_softmax(logits[:-1].double(), -1)
    nxt = torch.tensor(ids[1:])
    bits = (-lp[torch.arange(len(nxt)), nxt] / LN2).numpy()
    top = logits[:-1].argmax(-1).numpy()
    acc_next = np.array(accents[1:], bool)
    sel = np.arange(len(nxt)) >= start
    right = top == nxt.numpy()
    # cycles: runs ending at an accent
    cyc, ok, good = [], True, 0
    for t in range(len(nxt)):
        if not sel[t]:
            continue
        ok = ok and right[t]
        if acc_next[t]:
            cyc.append(ok)
            ok = True
    p_acc = torch.softmax(logits[:-1].double(), -1)[:, pair_ids[1]].numpy()
    return dict(acc_bits=float(bits[sel & acc_next].mean()) if (sel & acc_next).any() else float("nan"),
                base_bits=float(bits[sel & ~acc_next].mean()),
                acc_top=float(right[sel & acc_next].mean()) if (sel & acc_next).any() else float("nan"),
                base_top=float(right[sel & ~acc_next].mean()),
                cycles=float(np.mean(cyc)) if cyc else float("nan"),
                p_acc_at_acc=float(p_acc[sel & acc_next].mean()) if (sel & acc_next).any() else float("nan"),
                p_acc_at_base=float(p_acc[sel & ~acc_next].mean()))


def start_after_second_accent(accents):
    hits = [t for t, a in enumerate(accents) if a]
    return hits[1] if len(hits) > 1 else len(accents)


def direction(model, tok, pairs, layer, periods=(2, 3, 4, 5), rng=None):
    """Shared 'accent is next' direction at a layer: mean(next is accent) - mean(not),
    over base-token positions after the second accent, on calibration pairs."""
    rng = rng or random.Random(0)
    yes, no = [], []
    for pair in pairs:
        pid = ids_of(tok, pair)
        for d in periods:
            acc = stream(d, length_for(d, 8), rng.randrange(d))
            ids = tokens(acc, pid)
            with torch.no_grad():
                h = model.forward(torch.tensor([ids]), keep={layer})[1][layer][0]
            s = start_after_second_accent(acc)
            for t in range(s, len(acc) - 1):
                (yes if acc[t + 1] else no).append(h[t])
    return torch.stack(yes).mean(0) - torch.stack(no).mean(0)
