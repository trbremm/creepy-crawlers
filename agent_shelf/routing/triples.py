"""Three operation labels across two definitions and all menu orders."""
from itertools import permutations
from collections import Counter
import json
import sys
import numpy as np
from collect import HOME, collect
from intent import MENU, LABELS, GRAMMAR, brief, calc, operands
from director import features, SEEDS
from score_intent import predict

EXPLICIT = ("ADD for the combined count of both contestants",
            "GAP for the winning margin, how far ahead the winner finished",
            "MAX for the winner's own count, the winning score")
ORDERS = list(permutations(range(3)))
SYSTEMS = [brief([m[i] for i in o]) for m in (MENU, EXPLICIT) for o in ORDERS]
SCORES = [(38,14,(52,24,38)), (35,17,(52,18,35)),
          (41,17,(58,24,41)), (38,19,(57,19,38))]
QUESTIONS = ("How many flags did they capture altogether?",
             "By how many flags did the winner beat the other player?",
             "How many flags did the winner capture?")


def cases(split):
    for i,(a,b,answers) in enumerate(SCORES):
        for side,(u,v) in enumerate(((a,b),(b,a))):
            for label,q,target in zip(LABELS, QUESTIONS, answers):
                text = f"Kit captured {u} flags and Pat captured {v} flags. {q}"
                assert [l for l in LABELS if calc(l,*operands(text)) == target] == [label]
                yield f"{i}-{side}-{label}",text,target


def vote(labels):
    counts = Counter(labels)
    return max([labels[3], *labels], key=counts.get)


def pack(folder):
    return {path.stem:json.loads(path.read_text()) for path in sorted(folder.glob("*.json"))}


def score(records):
    if len(records) != len(SYSTEMS)*len(list(cases(None))):
        raise ValueError("Incomplete or unexpected menu records")
    rows = {}
    with np.load(HOME/"intent2"/"dispatch.npz") as net:
        for key,q,target in cases(None):
            choices = []
            for j,system in enumerate(SYSTEMS):
                r = records[f"{key}-{j}"]
                expected = (f"<|im_start|>system\n{system}<|im_end|>\n"
                            f"<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
                assert r["prompt"] == expected and r["grammar"] == GRAMMAR and 0 < r["tokens"] <= 12
                op = r["raw"].strip()
                assert op in LABELS and (calc(op,*operands(q))==target) == key.endswith(op)
                choices.append(op)
            x = features([q],net["vocab"].tolist())
            rows[key] = choices + [vote(choices[:6]),vote(choices[6:])] + [
                predict(net,f"text_{s}",x) for s in SEEDS]

    names = [style+"_"+"".join(LABELS[i][0] for i in order)
             for style in ("original","explicit") for order in ORDERS]
    names += ["original_vote","explicit_vote"] + [f"text_{s}" for s in SEEDS]

    def misses(indices):
        return [k for k,v in rows.items() if any(not k.endswith(v[i]) for i in indices)]
    def report(indices):
        bad = misses(indices)
        failed = {k.rsplit("-",1)[0] for k in bad}
        totals = {label:sum(not k.endswith(v[i]) for k,v in rows.items()
                            if k.endswith(label) for i in indices) for label in LABELS}
        return dict(misses=bad, triples=2*len(SCORES)-len(failed), errors=totals,
                    stable=[k for k in bad if len({rows[k][i] for i in indices})==1])
    return dict(rows=rows, readers={name:report([i]) for i,name in enumerate(names)},
                original=report(range(6)), explicit=report(range(6,12)),
                losses=[sorted(set(misses([i+6]))-set(misses([i]))) for i in range(6)],
                gains=[sorted(set(misses([i]))-set(misses([i+6]))) for i in range(6)])


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    if "--collect" in sys.argv:
        collect(folder,["fresh"],cases,lambda _:GRAMMAR,SYSTEMS)
    records = pack(folder) if folder.is_dir() else json.loads(folder.read_text())
    result = score(records)
    if "--pack" in sys.argv:
        with (HOME/(folder.name+".json")).open("x") as f:
            json.dump(records,f,indent=2)
    print(json.dumps(result,indent=2))
