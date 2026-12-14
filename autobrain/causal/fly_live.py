"""Fly the grown chain in the fly's own world (fly/fly.py), against the hand board and two broken chains.

    python autobrain/causal/fly_live.py            # 10 worlds x 20 s per arm -> results/fly_live.json
    WORLDS=3 SECS=5 python autobrain/causal/fly_live.py

Live body: the brain's wing commands change what it senses next. Exact adders and the perfect eye in every arm
(fly/fly.py ADDER=exact, EYE=perfect), so the arms differ only in the chain. No training, no seeds of a school;
worlds are fly.py's 500..509.

Arms:
  hand        fly/fly.py Brain as a person wired it
  grown       ChainBrain on the lines rules.grow writes from the blind overlay, numbers from fly_found.json
  no_rate     control: the overlay with the rate rung taken out (tilt moved by the wings directly); the wings'
              gains are also tried at 1/3, 1/10 and 1/30 so the control does not fail for size alone
  swapped     control: tilt and its rate in the wrong order (flow moved by halt, halt by tilt, tilt by the wings)
"""
import copy
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT/"fly"))
import fly as F          # noqa: E402  (fly/fly.py)
import rules             # noqa: E402
from fly_board import load   # noqa: E402

FL = F.FL


def arrow(v, part="all"):
    """A value as an arrow on the port: a single number rides in x; part y of an arrow rides in x too."""
    v = np.atleast_1d(np.asarray(v, dtype=float))
    if part == "y":
        return np.array([v[1], 0.0])
    if part == "x":
        return np.array([v[0], 0.0])
    return np.array([v[0], v[1] if len(v) > 1 else 0.0])


class ChainBrain:
    """Runs grown lines: every `add` line is one exact adder (its want of the tick before, minus its own sense now)."""

    def __init__(self, lines, overlay, found, scale=1.0):
        self.rungs = [l for l in lines if l["does"] == "add"]
        self.relays = [l for l in lines if l["does"] == "relay"]
        self.found, self.scale = found, scale
        self.part = {(s, x["by"]): x.get("part", "all") for s, ls in overlay["moved_by"].items() for x in ls}
        self.out = {l["acts"][0]: np.zeros(2) for l in self.rungs}
        self.eyeH, self.eyeV = F.PerfectEye("h"), F.PerfectEye("v")
        self.e = {"e_eyeH": np.zeros(2), "e_eyeV": np.zeros(2)}
        self.trace = {}

    def __call__(self, fly, fruit):
        s = F.senses(fly, fruit)
        prev, new = self.out, {}
        for l in self.rungs:
            own = l["senses"][-1]
            total = -self.found["own"][own]["gain"]*arrow(s[own])
            for w in l["senses"][:-1]:
                g = self.found["wants"].get(f"{own}<-{w}")
                if g is None:
                    continue                                   # a link the lineage has no number for
                if w in self.e:                                # a located arrow; the card says which part this rung moves
                    total = total + g["gain"]*arrow(self.e[w], self.part.get((w[2:], own), "all"))
                else:
                    total = total + g["gain"]*prev[w]
            new[l["acts"][0]] = total
        self.out = new
        self.e = {"e_eyeH": self.eyeH.step_true(fly, fruit), "e_eyeV": self.eyeV.step_true(fly, fruit)}
        # C3 + the hand hinge (scaffold, fly_found.json): which want reaches which muscle comes from the chain
        m = {}
        for l in self.relays:
            for act in l["acts"]:
                g = self.found["muscles"].get(f"{act}<-{l['senses'][0]}")
                if g:
                    w = new[l["senses"][0]]
                    own = l["senses"][0][2:]
                    part = self.part.get((own, act), "all")
                    m[(act, g.get("through", "all"))] = self.scale*g["gain"]*(w[1] if part == "y" else w[0])
        cz = max(float(np.dot(fly.Rm[:, 2], [0, 0, 1])), 0.3)
        phi = FL.PHI_HOVER*math.sqrt(max(1 + m.get(("stroke", "sum"), 0.0)/self.scale, 0)/cz)
        dr = m.get(("stroke", "difference"), 0.0)
        return dict(phiL=float(np.clip(phi*(1 - dr), 0, 3.0)), phiR=float(np.clip(phi*(1 + dr), 0, 3.0)),
                    phi0=float(np.clip(m.get(("phi0", "all"), 0.0), -0.6, 0.6)),
                    yaw=float(np.clip(m.get(("yaw", "all"), 0.0)/self.scale, -1, 1)))


def broken(overlay, found, kind):
    """The two controls as overlays (and the numbers renamed to the links they now sit on)."""
    o, f = copy.deepcopy(overlay), copy.deepcopy(found)
    mv = o["moved_by"]
    if kind == "no_rate":                       # tilt moved by the wings directly; the rate sense is not in the chain
        mv["tilt"] = mv.pop("halt")
        f["muscles"]["phi0<-w_tilt"] = f["muscles"].pop("phi0<-w_halt")
        f["muscles"]["stroke<-w_tilt"] = f["muscles"].pop("stroke<-w_halt")
    if kind == "swapped":                       # flow <- halt <- tilt <- wings
        wings = mv["halt"]
        mv["flow"], mv["halt"], mv["tilt"] = [dict(by="halt")], [dict(by="tilt")], wings
        mv["eyeV"] = [x for x in mv["eyeV"] if x["by"] != "tilt"]
        f["wants"]["halt<-w_flow"] = f["wants"].pop("tilt<-w_flow")
        f["wants"]["tilt<-w_halt"] = f["wants"].pop("halt<-w_tilt")
        f["muscles"]["phi0<-w_tilt"] = f["muscles"].pop("phi0<-w_halt")
        f["muscles"]["stroke<-w_tilt"] = f["muscles"].pop("stroke<-w_halt")
    return o, f


def main():
    card, overlay, found = load()
    worlds, secs = int(os.environ.get("WORLDS", "10")), float(os.environ.get("SECS", "20"))
    arms = [("hand", None, None, 1.0), ("grown", overlay, found, 1.0)]
    for scale in (1.0, 1/3, 1/10, 1/30):
        o, f = broken(overlay, found, "no_rate")
        arms.append((f"no_rate x{scale:.3g}", o, f, scale))
    o, f = broken(overlay, found, "swapped")
    arms.append(("swapped", o, f, 1.0))
    rows, chains = [], {}
    for name, o, f, scale in arms:
        if o is not None:
            lines, _ = rules.grow(card, o)
            chains[name] = [f"{l['does']} {l['senses']} -> {l['acts']}" for l in lines]
        for w in range(worlds):
            brain = F.make("exact", 1, 1.0, "perfect", w) if o is None else ChainBrain(lines, o, f, scale)
            r, _ = F.world(brain, 500 + w, secs)
            rows.append(dict(arm=name, world=w, **r))
        mine = [r for r in rows if r["arm"] == name]
        print(f"{name:14} eaten {sum(r['eaten'] for r in mine):4}  crashes {sum(r['crashes'] for r in mine):4}  "
              f"per world {[r['eaten'] for r in mine]}", flush=True)
    hand = [r for r in rows if r["arm"] == "hand"]
    grown = [r for r in rows if r["arm"] == "grown"]
    same = all({k: v for k, v in a.items() if k != "arm"} == {k: v for k, v in b.items() if k != "arm"}
               for a, b in zip(hand, grown))
    out = dict(format="fly-live", written_by="claude:kvy6fl", worlds=worlds, secs=secs, adders="exact", eye="perfect",
               grown_equals_hand_in_every_world=same,
               totals={n: dict(eaten=sum(r["eaten"] for r in rows if r["arm"] == n),
                               crashes=sum(r["crashes"] for r in rows if r["arm"] == n)) for n, *_ in arms},
               chains=chains, rows=rows)
    tag = os.environ.get("TAG", "")
    (HERE/"results"/f"fly_live{tag}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("grown equals hand in every world:", same)
    return 0


if __name__ == "__main__":
    sys.exit(main())
