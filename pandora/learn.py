"""Replay reviewed examples through Pandora before saving an opt-in phrase table."""
import json
from pathlib import Path

from .catalog import NO_MATCH, reply
from .language import trace


def normalize(text):
    return " ".join(text.casefold().split()).rstrip("?").strip()


def suggest(routes, question):
    """Look for two independent word changes demonstrated on the same phrase."""
    key = normalize(question)
    if key in routes:
        return None
    words = key.split()
    neighbors = {}
    bases = []
    for phrase in routes:
        other = phrase.split()
        if len(other) != len(words):
            continue
        changes = [(i, word) for i, word in enumerate(other) if word != words[i]]
        if len(changes) == 1:
            neighbors[changes[0]] = phrase
        elif len(changes) == 2:
            bases.append((phrase, *changes))
    targets = {routes[p] for p in neighbors.values()}
    if len(targets) != 1:
        return None
    target = targets.pop()
    evidence = None
    for base, first, second in bases:
        if first in neighbors and second in neighbors:
            if routes[base] != target:
                return None
            if evidence is None:
                evidence = (base, neighbors[first], neighbors[second])
    if evidence:
        return target, evidence
    return None


def validate(entries, pairs):
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("Expected a nonempty list of [phrase, operation] pairs.")
    routes = {}
    for pair in pairs:
        if not (isinstance(pair, list) and len(pair) == 2
                and all(isinstance(s, str) and s.strip() for s in pair)):
            raise ValueError("Each example needs a phrase and an operation name.")
        phrase, target = pair
        key = normalize(phrase)
        if not key or key in routes:
            raise ValueError(f"Empty or duplicate phrase {phrase!r}")
        record = entries.registry.record(target)
        if not record["source"]:
            raise ValueError(f"No supplier for {target}")
        routes[key] = record["operation"]
    return routes


def load(entries, path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("format") != "pandora.routes.v1":
        raise ValueError("Expected a route file saved by pandora learn.")
    return validate(entries, data.get("routes"))


def replay(entries, pairs):
    routes = validate(entries, pairs)
    for phrase, _ in pairs:
        target = routes[normalize(phrase)]
        if reply(entries, phrase, routes={}) != (NO_MATCH, []):
            raise ValueError(f"Pandora already answers {phrase!r}. Existing answers take priority.")
        if reply(entries, phrase, routes=routes) != trace(entries, target):
            raise ValueError(f"Replay failed for {phrase!r}")
    return routes


def save(routes, out):
    with Path(out).open("x", encoding="utf-8") as stream:
        json.dump({"format": "pandora.routes.v1", "routes": list(routes.items())},
                  stream, ensure_ascii=False, indent=2)


def learn(entries, examples, out):
    pairs = json.loads(Path(examples).read_text(encoding="utf-8-sig"))
    routes = replay(entries, pairs)
    save(routes, out)
    return routes
