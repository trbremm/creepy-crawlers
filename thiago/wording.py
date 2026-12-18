"""Learn two interchangeable spans from explicit examples, without a lexicon."""
from collections import defaultdict
import hashlib
import hmac
import re
import unicodedata

from . import ACTIONS

WINDOW = 24
MAX_EXAMPLES = 256


def encode(state, phrase):
    if not isinstance(phrase, str) or len(phrase) > 512:
        return []
    text = unicodedata.normalize("NFC", phrase).casefold().strip().rstrip(".!")
    units = re.findall(r"\w+|[^\w\s]", text)
    if not 1 <= len(units) <= 24:
        return []
    key = bytes.fromhex(state["key"])
    return [hmac.new(key, b"word\0" + unit.encode(), hashlib.sha256).hexdigest()[:32]
            for unit in units]


def splits(tokens):
    for i in range(1, len(tokens)):
        yield tokens[:i], tokens[i:]


def read(state, codes):
    """Complete an unseen pair of spans only with unanimous three-corner support."""
    if not codes:
        return None
    target = tuple(codes)
    examples = state.get("examples", [])
    edges = defaultdict(list)
    left, right = defaultdict(set), defaultdict(set)
    for row in examples:
        sequence = tuple(row["codes"])
        edges[sequence].append(row)
        for a, b in splits(sequence):
            left[a].add(b)
            right[b].add(a)

    support = {}
    if target in edges:
        support = {r["id"]: r["label"] for r in edges[target]}
        method = "reviewed"
    else:
        method = "combination"
        for a, b in splits(target):
            for d in left.get(a, ()):
                for c in right.get(b, ()):
                    # Preserve the cut. Equal concatenations can have different splits.
                    if d in left[c] and a+d != c+b:
                        for sequence in (a+d, c+d, c+b):
                            for r in edges[sequence]:
                                support[r["id"]] = r["label"]
    labels = set(support.values())
    if not labels:
        return None
    if len(labels) != 1:
        return dict(method="conflict", suggestion=None, evidence=sorted(support))
    label = labels.pop()
    return dict(method=method, suggestion=label if label in ACTIONS else None,
                evidence=sorted(support))


def teach(state, codes, label, source=None):
    if not state["enabled"] or not codes or label not in (*ACTIONS, "other"):
        raise ValueError("Expected an enabled observer, short phrase and valid label")
    examples = state.setdefault("examples", [])
    if len(examples) >= MAX_EXAMPLES:
        raise ValueError("Example limit reached")
    if any(r["codes"] == codes and r["label"] == label for r in examples):
        raise ValueError("Already taught")
    state["serial"] = state.get("serial", 0) + 1
    examples.append(dict(id=state["serial"], codes=codes, label=label, source=source))
    return state["serial"]


def relabel(state, number, label):
    row = next((r for r in state.get("examples", []) if r["id"] == number), None)
    if not row or label not in (*ACTIONS, "other"):
        raise ValueError("Unknown example or label")
    if any(r["codes"] == row["codes"] and r["label"] == label for r in state["examples"]):
        raise ValueError("Already taught")
    row["label"] = label
    invalidate(state, number)


def unlearn(state, number):
    examples = state.get("examples", [])
    row = next((r for r in examples if r["id"] == number), None)
    if not row:
        raise ValueError("Unknown example")
    examples.remove(row)
    invalidate(state, number)


def invalidate(state, number):
    for item in state["rows"]:
        if number in item.get("reading", {}).get("evidence", []):
            item.pop("reading")


def clear_buffer(state):
    for row in state["rows"]:
        row.pop("codes", None)


def observe(state, row, prompt):
    codes = encode(state, prompt)
    reading = read(state, codes)
    if reading:
        row["reading"] = reading
    if state.get("buffer") and codes:
        row["codes"] = codes
    if len(state["rows"]) > WINDOW:
        state["rows"][-WINDOW-1].pop("codes", None)
