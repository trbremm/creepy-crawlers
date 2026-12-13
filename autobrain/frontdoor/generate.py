"""Training requests for the front door (words -> pulse genome), from a grammar written AFTER heldout.json was frozen.

    python autobrain/frontdoor/generate.py [--n 20000] [--seed 0]  -> autobrain/out/frontdoor_train.json

Label = the beat in ticks (even, 4-16), or null = refuse. The held-out set was written first by the same author,
so the grammar's coverage of it is not independent (reported with the results)."""
import argparse
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
         10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
         18: "eighteen", 20: "twenty", 24: "twenty-four", 32: "thirty-two"}
ORD = {4: "fourth", 6: "sixth", 8: "eighth", 10: "tenth", 12: "twelfth", 14: "fourteenth", 16: "sixteenth"}
VERB = ["flash", "blink", "pulse", "light up", "fire", "glow", "beat", "tick", "strobe", "ping"]
THING = ["a light", "a lamp", "a pulse", "a blinker", "a clock", "a ring", "a beacon", "an led", "a flasher"]
UNIT = ["ticks", "steps", "ticks", "time steps", "clock ticks"]
PRE = ["", "", "", "please ", "can you ", "i need ", "make ", "build ", "grow ", "i'd like ", "give me "]
POST = ["", "", "", ".", "!", " please", " thanks", "?"]


def num(n, r):
    return WORDS.get(n, str(n)) if r.random() < 0.35 and n in WORDS else str(n)


def valid(r, t):
    v, u, th = r.choice(VERB), r.choice(UNIT), r.choice(THING)
    k = r.choice([2, 3, 4])
    forms = [
        f"{v} every {num(t, r)} {u}",
        f"{v} once every {num(t, r)} {u}",
        f"{th} that {v}s every {num(t, r)} {u}",
        f"{th} with a period of {num(t, r)} {u}",
        f"{th} with period {num(t, r)}",
        f"{num(t, r)}-tick {th.split()[-1]}",
        f"{v} on every {ORD[t]} tick" if t in ORD else f"{v} every {t} {u}",
        f"one {v} per {num(t, r)} {u}",
        f"{v} {k} times per {num(k*t, r)} {u}" if k*t in WORDS or r.random() < .5 else f"{v} every {t} {u}",
        f"period {num(t, r)}",
        f"beat of {num(t, r)} {u}",
        f"{v} at ticks 0, {t}, {2*t}",
        f"{v} every {num(t//2, r)} {u}, but half as often" if t//2 >= 2 else f"{v} every {t} {u}",
        f"{v} every {num(2*t, r)} {u}, but twice as fast" if 2*t in WORDS else f"{v} every {t} {u}",
    ]
    return r.choice(forms)


def refuse(r):
    v, u, th = r.choice(VERB), r.choice(UNIT), r.choice(THING)
    bad = r.choice([1, 2, 3, 5, 7, 9, 11, 13, 15, 17, 18, 20, 24, 32, 50, 64])
    forms = [
        f"{v} every {num(bad, r)} {u}",
        f"{th} with a period of {bad}",
        f"{v} every {r.choice([4, 6, 8, 10])} or {r.choice([12, 14, 16])} {u}",
        f"{v} every {r.choice([4, 6, 8])} {u} and every {r.choice([10, 12, 14])} {u}",
        f"{v} every {r.choice([4, 6, 8, 10])} seconds",
        f"{v} every {r.choice(['2.5', '4.5', '7.5'])} {u}",
        f"{v} randomly",
        f"never {v}",
        f"{v} as fast as possible",
        r.choice(["walk to the food", "turn left", "swim away from the shark", "sing a song",
                  "stop", "what time is it", "draw a circle", "count to ten"]),
    ]
    return r.choice(forms)


def make(n, seed):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        if r.random() < 0.3:
            s, t = refuse(r), None
        else:
            t = r.choice(range(4, 17, 2))
            s = valid(r, t)
        s = (r.choice(PRE) + s + r.choice(POST)).strip()
        if r.random() < 0.3:
            s = s.capitalize()
        out.append([s, t])
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--n", type=int, default=20000)
    a.add_argument("--seed", type=int, default=0)
    a = a.parse_args()
    data = make(a.n, a.seed)
    (ROOT/"autobrain/out/frontdoor_train.json").write_text(json.dumps(dict(seed=a.seed, items=data)) + "\n")
    print(len(data), "requests;", sum(t is None for _, t in data), "to refuse; e.g.", data[:4])
