"""Recorded runs for the toy page (docs/graft/recorded.json): the model writes the stream itself,
with no graft, with the ring organ, and with the organ's entries scrambled. Same loop as docs/graft/worker.js.

  python graft/export_toy.py
"""
import json, os, random
import torch
from core import *

torch.set_num_threads(int(os.environ.get("THREADS", "4")))
HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS, BETA, P, Q = range(8, 12), 10.0, 9, 11
_r = random.Random(7)
SCR = [_r.sample(range(P), P), _r.sample(range(Q), Q)]      # the same scramble as beat.py
PAIRS = [("zip", "bang"), ("black", "white"), ("tea", "coffee")]
THIRD = "moon"
PERIODS = [3, 5, 8, 13, 21]


def run(tok, model, pair, d, arm, third=None, prompt_cycles=3, write_cycles=3):
    base, accent = ids_of(tok, pair)
    third_id = tok.encode(" " + third)[0] if third else None
    ids = [accent if t % d == d - 1 else base for t in range(prompt_cycles * d)]
    if third:
        ids[-1] = third_id
    organ = None if arm == "bare" else Rings(P, Q, scramble=SCR if arm == "scrambled" else None)
    steps, lags, total = [], [], (prompt_cycles + write_cycles) * d
    for t in range(total):
        tokn = ids[t]
        lag = organ.hear(int(tokn != base))[1] if organ else None
        lags.append(lag)
        step = dict(t=t, word=tok.decode([tokn]), written=t >= prompt_cycles * d, lag=lag,
                    kind="base" if tokn == base else "accent" if tokn == accent else "third" if tokn == third_id else "other",
                    lookAt=(t + 1 - lag) if lag and t + 1 - lag >= 0 else None,
                    rings=dict(a=organ.a, b=organ.b, ea=organ.ea, eb=organ.eb) if organ else None)
        if prompt_cycles * d - 1 <= t < total - 1:
            look = None
            if organ:
                m = look_back(lags, t + 1, BETA)
                look = {l: m[None] for l in LAYERS}
            with torch.no_grad():
                pr = torch.softmax(model.forward(torch.tensor([ids]), look=look)[0, -1].double(), -1)
            top = int(pr.argmax())
            step["next"] = dict(pAccent=round(float(pr[accent]), 4), pBase=round(float(pr[base]), 4),
                                pThird=round(float(pr[third_id]), 4) if third else None, top=tok.decode([top]))
            ids.append(top)
        steps.append(step)
    return dict(base=pair[0], accent=pair[1], third=third, d=d, arm=arm, steps=steps)


def main():
    tok, model = load()
    runs = []
    for pair in PAIRS:
        for d in PERIODS:
            for arm in ["bare", "rings", "scrambled"]:
                runs.append(run(tok, model, pair, d, arm))
            for arm in ["bare", "rings"]:
                runs.append(run(tok, model, pair, d, arm, third=THIRD))
        print(pair, flush=True)
    json.dump(dict(rings=[P, Q], strength=BETA, layers=list(LAYERS), scramble=SCR, pairs=PAIRS, periods=PERIODS,
                   third=THIRD, runs=runs), open(os.path.join(HERE, "..", "docs", "graft", "recorded.json"), "w"), separators=(",", ":"))


if __name__ == "__main__":
    main()
