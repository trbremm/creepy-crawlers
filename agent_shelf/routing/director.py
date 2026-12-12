"""Offline director. Only word presence reaches the three success predictors."""
from collections import Counter
import json
import re
import sys
import numpy as np
from collect import HOME, cases

SEEDS = (11, 29, 47)
NAMES = ("add", "gap", "max")
CUES = ({"sum", "add", "total", "combine"},
        {"gap", "difference", "apart", "far", "much"},
        {"maximum", "larger", "greater", "bigger"})


def words(question):
    return set(re.findall("[a-z]+", question.lower()))


def manual(question):
    # A comparison of magnitudes can itself ask for their difference.
    tokens = words(question)
    priority = (1, 0, 2) if "much" in tokens else (0, 1, 2)
    return sorted(priority, key=lambda i: not tokens.intersection(CUES[i]))


def features(questions, vocabulary):
    return np.array([[float(word in tokens) for word in vocabulary]
                     for tokens in map(words, questions)])


def parse(text):
    text = text.strip()
    return int(text) if re.fullmatch("[0-9]+", text) else None


def records(folder, split):
    for key, question, target in cases(split):
        raw = [json.loads((folder/f"{key}-{j}.json").read_text())["raw"] for j in range(4)]
        yield key, question, target, list(map(parse, raw)), raw


def forward(x, w, b, v, c):
    h = np.tanh(x @ w + b)
    return h, 1 / (1 + np.exp(-(h @ v + c)))


def train(x, y, seed):
    rng = np.random.default_rng(seed)
    w = rng.normal(0, .2, (x.shape[1], 8))
    b = np.zeros(8)
    v = rng.normal(0, .2, (8, 3))
    c = np.zeros(3)
    for _ in range(1500):
        h, p = forward(x, w, b, v, c)
        err = (p - y) / len(x)
        hidden = (err @ v.T) * (1 - h*h)
        w -= .15 * (x.T @ hidden + .001*w)
        b -= .15 * hidden.sum(0)
        v -= .15 * (h.T @ err + .001*v)
        c -= .15 * err.sum(0)
    return w, b, v, c


def freeze(folder):
    rows = list(records(folder, "train"))
    questions = [r[1] for r in rows]
    vocab = sorted(set.union(*map(words, questions)))
    x = features(questions, vocab)
    y = np.array([[z == target for z in replies[:3]] for _, _, target, replies, _ in rows])
    arrays = {"vocab": vocab}
    for seed in SEEDS:
        weights = train(x, y, seed)
        arrays.update({f"{seed}_{i}": a for i, a in enumerate(weights)})
        indices = forward(x, *weights)[1].argmax(1)
        print(seed, "training hits", y[np.arange(len(y)), indices].sum())
    with (folder/"frozen.npz").open("xb") as f:
        np.savez(f, **arrays)


def vote(values):
    valid = [v for v in values if v is not None]
    return Counter(valid).most_common(1)[0][0] if valid else None


def replay(folder, split, rows=None):
    with np.load(folder/"frozen.npz") as model:
        vocab = model["vocab"].tolist()
        nets = {str(s): [model[f"{s}_{i}"] for i in range(4)] for s in SEEDS}
    trace = []
    for key, question, target, answers, raw in (records(folder, split) if rows is None else rows):
        x = features([question], vocab)
        probabilities = {s: forward(x, *net)[1][0].tolist() for s, net in nets.items()}
        orders = {s: sorted(range(3), key=lambda j: -p[j]) for s, p in probabilities.items()}
        orders["manual"] = manual(question)
        specialists = answers[:3]
        chosen = dict(zip(NAMES, specialists))
        chosen.update(general=answers[3], vote=vote(specialists))
        chosen.update({s: specialists[order[0]] for s, order in orders.items()})
        hits = {name: int(value == target) for name, value in chosen.items()}
        count = specialists.count(target)
        hits.update(random=count/3, ceiling=int(count > 0))
        invalid = {name: int(value is None) for name, value in chosen.items()}
        invalid["random"] = specialists.count(None)/3
        recover = {s: int(not hits[s] and specialists[order[1]] == target)
                   for s, order in orders.items()}
        recover["random"] = (1-count/3)*count/2
        trace.append(dict(key=key, question=question, raw=raw, target=target, answers=answers,
                          probabilities=probabilities, orders=orders, hits=hits,
                          invalid=invalid, recover=recover))
    print(split, len(trace), "unanimous valid", sum(len(set(r["answers"][:3])) == 1
          and r["answers"][0] is not None for r in trace))
    summary = {}
    for name in trace[0]["hits"]:
        hits = sum(r["hits"][name] for r in trace)
        result = dict(hits=hits)
        if name != "ceiling":
            result.update(invalid=sum(r["invalid"][name] for r in trace),
                          calls=len(trace)*(3 if name == "vote" else 1))
        if name in trace[0]["recover"]:
            extra = sum(r["recover"][name] for r in trace)
            result.update(recovered=extra, final=hits+extra, total_calls=2*len(trace)-hits)
        summary[name] = result
        print(name, *(f"{k}={v:.2f}" for k,v in result.items()))
    return dict(summary=summary, trace=trace)


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    if sys.argv[2] == "freeze":
        freeze(folder)
    elif sys.argv[2] == "score":
        results = {split: replay(folder, split) for split in ("train", "matched", "transfer")}
        (folder/"report.json").write_text(json.dumps(results, indent=2))
    else:
        raise ValueError("Choose freeze or score")
