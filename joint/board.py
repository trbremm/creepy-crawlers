"""One compiled head per organ: the two-need card's brain, composed from the lowered fish board.

The bud genome grows one organ per sense. The compiler's designer writes one steer line however many needs the
card has (and no line at all for a need to avoid). Here each need gets its own copy of the compiled fish head
(module fish/head of volumes/held/fish_twowant2.json: bearing_s2 ring, steer_s2, vigour threshold). A need to
avoid is the SAME head through a sign seam (gain -1 on its steer: the genome's half turn of the sensor heads).
The steers add (hand op, clipped to the cord's range), the vigours take the larger. Body, cord and joints are
the fish's, untouched.

    python -m joint.board            # the avoid clash on seam, straight and muted wiring -> results/clash.json
"""
import copy
from fractions import Fraction
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
FISH = ROOT/"volumes/held/fish_twowant2.json"
N = 12


def compose(card, seam=None, eye_gain=1.0):
    """card (two needs, one ring sense each) -> wiring board with entry `forager`.
    seam: per need, the gain on its steer; default +1 approach, -1 avoid (0 = that organ muted)."""
    b = json.loads(FISH.read_bytes())
    needs = card["needs"]
    seam = [(1 if n["approach"] else -1) for n in needs] if seam is None else seam
    fish = b["modules"]["fish"]
    nodes = {"body": copy.deepcopy(fish["nodes"]["body"])}
    inputs = {"kick": fish["inputs"]["kick"], "closed": fish["inputs"]["closed"]}
    steers, vigs = [], []
    for k, need in enumerate(needs):
        port = need["sensed_by"]
        wires = {}
        for i in range(N):
            inputs[f"{port}{i}"] = "dip64"
            src = f"@{port}{i}"
            if eye_gain != 1.0:                       # the tissue rider's firing gain, read as a gain on the sense port
                nodes[f"{port}__gain{i}"] = {"op": "scale_dip", "inputs": [src, {"value": str(Fraction(eye_gain).limit_denominator(100))}]}
                src = f"{port}__gain{i}.out"
            wires[f"eye{i}"] = src
        nodes[f"organ{k}"] = {"use": "fish/head", "inputs": wires}
        nodes[f"seam{k}"] = {"op": "scale_dip", "inputs": [f"organ{k}.s", {"value": str(int(seam[k]))}]}
        steers.append(f"seam{k}.out")
        vigs.append(f"organ{k}.v")
    nodes["steer_xa"] = {"op": "dip_x", "inputs": [steers[0]]}
    nodes["steer_xb"] = {"op": "dip_x", "inputs": [steers[1]]}
    nodes["steer_s"] = {"op": "plus", "inputs": ["steer_xa.out", "steer_xb.out"]}
    nodes["steer_sum"] = {"op": "x_of", "inputs": ["steer_s.out"]}
    nodes["steer"] = {"op": "clip_dip", "inputs": ["steer_sum.out", {"value": "3/2"}]}
    nodes["vigour"] = {"op": "max", "inputs": vigs}
    cord = copy.deepcopy(fish["nodes"]["cord"])
    cord["inputs"].update(s="steer.out", v="vigour.out")
    nodes["cord"] = cord
    for i in range(N):
        nodes[f"joint{i}"] = copy.deepcopy(fish["nodes"][f"joint{i}"])
    outputs = dict(fish["outputs"])
    outputs.update(s={"type": "dip64", "source": "steer.out"}, v={"type": "dip64", "source": "vigour.out"},
                   **{f"s{k}": {"type": "dip64", "source": f"organ{k}.s"} for k in range(len(needs))})
    b["modules"]["forager"] = dict(inputs=inputs, nodes=nodes, outputs=outputs)
    del b["modules"]["fish"]
    b["entry"] = "forager"
    b["description"] = (f"Two organs from the card {card['name']}: one compiled fish head per need, seam gains {seam}, "
                        "steers added and clipped, vigour the larger. Composed by joint/board.py from fish_twowant2.json.")
    return b


class Brain:
    """the built board as {step(senses) -> bends}"""
    def __init__(self, card, **kw):
        from volumes import artifacts as api
        from volumes.mixed_board import MixedRunner
        from volumes.clash import host
        self.ports = [n["sensed_by"] for n in card["needs"]]
        self.r = MixedRunner(api.build(compose(card, **kw))["payload"]["board"])
        self.host, self.t, self.out = host, 0, {}

    def step(self, senses):
        row = {f"{p}{i}": float(senses[p][i]) for p in self.ports for i in range(N)}
        self.out = self.r.step({**row, **self.host(self.t)})
        self.t += 1
        return [self.out[f"bend{i}"] for i in range(N)]


def blob(k):
    x = [0.0]*N
    x[k % N] = 1.0
    return x


def avoid_clash(card, seam=None):
    """The turn clash mirrored for the hunter organ: a hunter 3 directions to one side, nothing else in view.
    Passes when the steer leans away from it on both sides (the sign of what the food organ does for food)."""
    rows = {}
    for organ, port in enumerate(n["sensed_by"] for n in card["needs"]):
        got = []
        for side in (3, -3):
            br = Brain(card, seam=seam)
            for _ in range(12):
                br.step({p: (blob(side) if p == port else [0.0]*N) for p in br.ports})
            got.append(br.out["s"])
        rows[port] = got
    food, hunt = rows[card["needs"][0]["sensed_by"]], rows[card["needs"][1]["sensed_by"]]
    want = [(-1 if card["needs"][1]["approach"] else 1)*(-x) for x in food]       # away = the food organ's lean, reversed
    ok = all(abs(h) > 0.05 and (h > 0) == (w > 0) for h, w in zip(hunt, want)) and abs(hunt[0] - hunt[1]) > 0.1
    return dict(steer_food_blob=food, steer_hunter_blob=hunt, passes=bool(ok))


def main():
    from .translate import card_from_genome
    card, _ = card_from_genome("011110")
    out = {name: avoid_clash(card, seam) for name, seam in (("seam", None), ("straight", [1, 1]), ("muted", [1, 0]))}
    (HERE/"results"/"clash.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out.items():
        print(f"{k:9s} food blob right/left s = {v['steer_food_blob'][0]:+.3f} {v['steer_food_blob'][1]:+.3f}   "
              f"hunter blob right/left s = {v['steer_hunter_blob'][0]:+.3f} {v['steer_hunter_blob'][1]:+.3f}   avoid clash {'pass' if v['passes'] else 'FAIL'}")


if __name__ == "__main__":
    main()
