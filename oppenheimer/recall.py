"""Rank log addresses. A record is data and can never change a role."""
from collections import Counter
import json
from math import log
from pathlib import Path
import random
import re
import subprocess

import lookup
from agent_shelf.compose import compose

HOME = Path(__file__).resolve().parent
ROOT = HOME.parent
BASE = "a822c0ab559b0565e765734d797ed1b89e681251"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def genome(path=HOME / "genome.json"):
    spec = json.loads(read(path))
    if (set(spec) != {"version", "budget", "roles", "title_weight"}
            or spec["version"] != 1
            or type(spec["budget"]) is not int or not 1 <= spec["budget"] <= 10
            or type(spec["title_weight"]) is not int or not 0 <= spec["title_weight"] <= 10
            or not isinstance(spec["roles"], dict) or not spec["roles"]):
        raise ValueError("Invalid Oppenheimer genome")
    boards = {}
    for role, name in spec["roles"].items():
        if not role.isidentifier() or not isinstance(name, str) or not name.isidentifier():
            raise ValueError("Invalid board name")
        boards[role] = compose(read(ROOT / "agent_shelf" / (name + ".board")))
    return spec, boards


def archive(revision="HEAD", folder="log"):
    """Read committed blobs together, excluding drafts and local files."""
    rows = git("ls-tree", "-r", "-z", revision, "--", folder).split(b"\0")
    entries = []
    for row in rows:
        if not row:
            continue
        meta, name = row.decode().split("\t", 1)
        if meta.startswith("100") and re.fullmatch(r"log/2\d{3}-\d\d-\d\d/\d{4}-.+\.md", name):
            entries.append((name, meta.split()[2]))
    data = subprocess.check_output(["git", "cat-file", "--batch"], cwd=ROOT,
                                   input="".join(sha + "\n" for _, sha in entries).encode())
    result = {}
    pos = 0
    for name, sha in entries:
        start = data.index(b"\n", pos) + 1
        key, kind, size = data[pos:start].split()
        if key.decode() != sha or kind != b"blob":
            raise ValueError(name)
        pos = start + int(size) + 1
        result[name] = data[start:pos-1].decode("utf-8-sig", "replace")
    return result


def clean(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()


def rank(records, question, spec, mode="associated", seed=41):
    if mode == "none":
        return []
    query = lookup.words(question)
    paths = sorted(records, reverse=True)
    titles = {p: records[p].split("\n", 1)[0].strip("# ") for p in paths}
    n = spec["budget"]
    if mode in {"keyword", "body", "titles"}:
        rows = [dict(key=clean(records[p]) if mode == "body" else titles[p], path=p) for p in paths]
        return [{"source": r["path"], "matched": [mode]}
                for r in lookup.best(query, rows, n, (1 if len(query) == 1 else .5) if mode == "keyword" else .00001)]
    # Keep one ranking, permute only its destinations in the negative control.
    destinations = paths.copy()
    if mode == "shuffled":
        random.Random(seed).shuffle(destinations)
    elif mode != "associated":
        raise ValueError(mode)
    terms = set(query)
    docs = []
    frequency = Counter()
    for path in paths:
        body = clean(records[path])
        counts = Counter(w for w in lookup.words(body) if w in terms)
        for word in set(lookup.words(titles[path])) & terms:
            counts[word] += spec["title_weight"]
        frequency.update(counts.keys())
        docs.append(counts)
    hits = []
    for path, counts in zip(destinations, docs):
        if counts:
            weights = {w: (1 + log(c)) * log((len(paths)+1)/frequency[w])
                       for w, c in sorted(counts.items())}
            hits.append(dict(source=path, score=round(sum(weights.values()), 6),
                             matched=sorted(weights, key=weights.get, reverse=True)))
    return sorted(hits, key=lambda x: -x["score"])[:n]
