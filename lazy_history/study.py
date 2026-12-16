"""Run python -S -m lazy_history.study from the repository root with Node 22."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import subprocess

from babel_listener.listen import grow
from basis.language import network
from label_feedback.memory import develop, GENE
from label_feedback.stages import split

HERE = Path(__file__).parent
SOURCE = HERE.parent / "graft_search/child.json"
BITS = (0, 1)
WORDS = tuple(product(BITS, repeat=5))
LATE = tuple(product(BITS, repeat=2))


def reference():
    listeners = [grow(SOURCE, missing=pad)[0] for pad in BITS]

    def answer(word, reply, pulse, pad):
        events = []
        buy, door = listeners[pad](word, lambda: events.append("ask") or reply,
                                   lambda: events.append("pulse") or pulse)
        assert events == ["ask"] * buy + ["pulse"]
        return buy, door

    return answer


def controls(answer):
    # Cut the newest wire before growing anything. Then grant every fixed
    # subset its best possible purchase function, even an arbitrary lookup.
    pay = {h: answer(h, 0, 0, 0)[0] for h in WORDS}
    cut = [h for h in WORDS if pay[h] != pay[h[:-1]+(0,)]]
    assert cut
    errors = {}
    for width in range(6):
        for slots in combinations(range(5), width):
            buckets = defaultdict(Counter)
            for h in WORDS:
                buckets[tuple(h[i] for i in slots)][pay[h]] += 1
            name = "".join("abcde"[i] for i in slots)
            errors[name] = sum(min(c[0], c[1]) for c in buckets.values())
    assert [k for k, v in errors.items() if not v] == ["abcde"]
    return dict(cut_e=["".join(map(str, h)) for h in cut], fixed_buy_errors=errors)


def check_trace(schedule, traces):
    gene = json.loads(GENE.read_text())
    assert gene == develop()
    program = network(gene["cells"], gene["inputs"], gene["gates"])
    for pad, trace in zip(BITS, traces, strict=True):
        step, sizes = split(program, "buy", {"reply", "pulse"})
        assert sizes == (144, 37)
        miss = None
        for (reply, truth, report), row in zip(schedule, trace, strict=True):
            def supply(buy):
                return dict(reply=reply if buy else pad, pulse=reply if truth else 1)

            out = step(dict(seen=int(miss is not None), miss=miss or 0), supply)
            assert (out["buy"], out["door"]) == (row["buy"], row["door"])
            assert "".join(str(int(out[k])) for k in "abcde") == row["word"]
            miss = int(out["door"]) ^ truth if report else None


def counts(rows):
    paths = Counter(r["path"] for r in rows)
    return dict(turns=len(rows), buys=sum(r["buy"] for r in rows),
                paths=dict(paths), before=sum(r["before"] for r in rows),
                fetches=sum(len(r["path"]) for r in rows),
                requests=sum(r["requests"] for r in rows))


def study():
    answer = reference()
    result = controls(answer)
    # Complete supervision, one pad. The other pad is checked below.
    table = [[answer(h, 0, 0, 0)[0]] + [answer(h, r, p, 0)[1] for r, p in LATE]
             for h in WORDS]
    rng = Random(19714)
    events = tuple(product(BITS, repeat=3))
    schedule = [rng.choice(events) for _ in range(257)]
    raw = subprocess.run(["node", str(HERE / "probe.mjs")], check=True,
                         input=json.dumps(dict(rows=table, schedule=schedule)),
                         text=True, stdout=subprocess.PIPE)
    data = json.loads(raw.stdout)
    cases = data["cases"]
    paths = defaultdict(list)
    for (h, r, p, pad), row in zip(product(WORDS, BITS, BITS, BITS), cases, strict=True):
        word = "".join(map(str, h))
        assert (word, r, p, pad) == tuple(row[k] for k in ("word", "reply", "pulse", "pad"))
        assert (row["buy"], row["door"]) == answer(h, r, p, pad)
        assert row["cutBuy"] == answer(h[:-1]+(0,), r, p, pad)[0]
        path, n = row["path"], row["before"]
        paths[word].append(path[:n] + "/" + path[n:])
    check_trace(schedule, data["traces"])
    result.update(uniform=counts(cases), seed=19714,
                  by_pad=list(map(counts, data["traces"])), paths=dict(paths))
    return result, data["gene"]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result, gene = study()
    print({k: v for k, v in result.items() if k != "paths"})
    for name, obj in (("results", result), ("gene", gene)):
        frozen = HERE / (name + ".json")
        assert json.loads(frozen.read_text()) == obj, f"Drift in {name}"
    print("00001 before/after buy, reply pulse pad in binary order:", result["paths"]["00001"])
