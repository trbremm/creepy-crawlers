"""Replay only the public prompt and digit preference of each archived query."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

HOME = Path(__file__).resolve().parent
SOURCE = HOME.parent / "agent_shelf/information/organ1"
WORLD = list(itertools.product(range(2), repeat=3))


def flip(bits, i):
    return bits[:i] + (1 - bits[i],) + bits[i+1:]


def read_panel(raw):
    data = json.loads(raw)
    if data["model"] != "SmolLM2-135M":
        raise ValueError("unexpected reader")
    bank = {}
    for row in data["records"]:
        a, b, c, query = row["prompt"].splitlines()
        fields = [line.split() for line in (a, b, c)]
        names = tuple(field[1] for field in fields)
        if query != f">>> print({names[1]})":
            continue
        bits = tuple(int(field[-1]) for field in fields)
        scores = bank.setdefault(names, {})
        if bits in scores or not math.isfinite(row["logit"]):
            raise ValueError(row["prompt"])
        scores[bits] = row["logit"]
    if not bank or any(set(s) != set(WORLD) for s in bank.values()):
        raise ValueError("need a complete cube per name triple")
    return bank


def replay(bank):
    effects, rows = {}, []
    for names, scores in bank.items():
        key = "/".join(names)
        effects[key] = [
            sum(abs(scores[x] - scores[flip(x, i)]) for x in WORLD if not x[i]) / 4
            for i in range(3)]
        for x in WORLD:
            answer = int(scores[x] > 0)
            other = scores[flip(x, 2)]
            wrong = answer != x[1]
            rows.append(dict(names=key, bits="".join(map(str, x)), score=scores[x],
                             answer=answer, changed_score=other, alarm=answer != (other > 0),
                             wrong=wrong, lost=x[2*answer] != x[2*x[1]]))
    flagged = [r for r in rows if r["alarm"]]
    # Stable input order breaks margin ties. One budget per panel.
    low = sorted(rows, key=lambda r: abs(r["score"]))[:len(flagged)]

    def count(subset):
        return dict(n=len(subset), errors=sum(r["wrong"] for r in subset),
                    losses=sum(r["lost"] for r in subset))

    return dict(groups=len(bank), wins=[sum(v[i] > max(v[:i]+v[i+1:])
                for v in effects.values()) for i in range(3)], all=count(rows),
                alarm=count(flagged), margin=count(low), effects=effects, rows=rows)


def experiment():
    panels = {}
    for label, size in (("trial", 13), ("confirmation", 12)):
        raw = (SOURCE / label / "raw.json").read_bytes()
        bank = read_panel(raw)
        if len(bank) != size:
            raise ValueError(label)
        panels[label] = dict(sha256=hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), **replay(bank))
    return panels


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    panels = experiment()
    path = HOME / "report.json"
    if args.check:
        if panels != json.loads(path.read_text()):
            raise SystemExit("replay differs from saved evidence")
    else:
        with path.open("x") as out:
            json.dump(panels, out, indent=2)
            out.write("\n")
    for name, panel in panels.items():
        print(name, {k: panel[k] for k in ("groups", "wins", "all", "alarm", "margin")})
