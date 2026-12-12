"""Audit the recorded decoder settings before scoring any route."""
import json
import sys
import numpy as np
from director import SEEDS, features, forward, manual, parse
from intent import HOME, SYSTEMS, GRAMMAR, LABELS, questions, calc, operands, verify


def audit(folder, key, q):
    raw = []
    for i, system in enumerate(SYSTEMS):
        r = json.loads((folder/f"{key}-{i}.json").read_text())
        if r["grammar"] != (GRAMMAR if i < 2 else None):
            raise ValueError(f"Incorrect grammar on {key} role {i}")
        assert r["tokens"] <= 12
        assert r["prompt"] == (f"<|im_start|>system\n{system}<|im_end|>\n"
                               f"<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
        raw.append(r["raw"])
    return raw


def predict(net, prefix, x):
    return LABELS[int(forward(x, *(net[f"{prefix}_{i}"] for i in range(4)))[1].argmax())]


def routes(q, raw, old, net):
    orders = dict(primary=raw[0].strip(), reversed=raw[1].strip(), keyword=LABELS[manual(q)[0]])
    for s in SEEDS:
        orders[f"old{s}"] = predict(old, s, features([q], old["vocab"].tolist()))
        orders[f"text{s}"] = predict(net, f"text_{s}", features([q], net["vocab"].tolist()))
        for name in ("primary","reversed"):
            op = orders[name]
            orders[f"{name}{s}"] = (predict(net, f"wire_{s}", np.eye(3)[[LABELS.index(op)]])
                                   if op in LABELS else None)
    return orders


def score(folder):
    verify()
    rows = []
    with np.load(HOME/"first/frozen.npz") as old, np.load(folder/"dispatch.npz") as net:
        for key,q,t in questions(None):
            raw = audit(folder,key,q)
            ops = routes(q,raw,old,net)
            answers = {name:calc(op,*operands(q)) for name,op in ops.items()}
            answers.update(max_reader=parse(raw[2]), general=parse(raw[3]))
            rows.append(dict(key=key, question=q, target=t, expected=LABELS[int(key[-1])],
                             raw=raw, operations=ops, answers=answers))
    summary = {}
    for name in rows[0]["answers"]:
        result = dict(hits=sum(r["answers"][name] == r["target"] for r in rows),
                      invalid=sum(r["answers"][name] is None for r in rows))
        if name in rows[0]["operations"]:
            result["operation_hits"] = sum(r["operations"][name] == r["expected"] for r in rows)
            assert result["operation_hits"] == result["hits"]
        summary[name] = result
    agreement = sum(r["operations"]["primary"] == r["operations"]["reversed"] for r in rows)
    return dict(summary=summary, agreement=agreement, rows=rows)


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    result = score(folder)
    for r in result["rows"]:
        print(r["key"], r["expected"], r["raw"][:2], r["answers"]["max_reader"], r["answers"]["general"])
    print("Agreement",result["agreement"])
    for name, counts in result["summary"].items():
        print(name,counts)
    (folder/"report.json").write_text(json.dumps(result,indent=2))
