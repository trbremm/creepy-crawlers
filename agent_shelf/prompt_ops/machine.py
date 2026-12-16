"""Finite, typed, straight-line interpreter. No execution of prompt text."""
from functools import lru_cache
import json
from pathlib import Path
from .surfaces import ask, facts, wire

HERE = Path(__file__).parent
REVIEW = json.loads((HERE/"review.json").read_text())


@lru_cache
def records():
    data = json.loads((HERE/"smol/raw.json").read_text())
    bank = {r["prompt"]: r for r in data["records"]}
    if len(bank) != len(data["records"]):
        raise ValueError("ambiguous replay")
    return bank


def move(scene, name, position):
    if position == "keep":
        return scene
    items = list(scene)
    item = next(p for p in items if p[0] == name)
    items.remove(item)
    items.insert({"first": 0, "middle": 1, "last": 2}[position], item)
    return tuple(items)


def program(left="keep", right="keep", receiver="exact", reverse=False, shared=False):
    """Inherit the role. Each edit is local to one occurrence."""
    nodes = [row.copy() for row in REVIEW]
    nodes[0][-1], nodes[1][-1], nodes[4][-1] = left, right, receiver
    if reverse:
        nodes[2], nodes[3] = nodes[3], nodes[2]
    if shared:
        nodes[3][-1] = nodes[2][0]
    return nodes


def run(nodes, scene, names, bank=None, selector=None):
    if (len(scene) != 3 or len(set(names)) != 3 or set(dict(scene)) != set(names)
            or any(type(v) is not int or v not in (0, 1) for _, v in scene)):
        raise ValueError("need three distinct binary assignments")
    env = {"input": tuple(scene)}
    transcript, calls = {}, []

    def query(prompt):
        record = (records() if bank is None else bank).get(prompt)
        if record is None:
            raise ValueError(f"unmeasured prompt {prompt!r}")
        calls.append(prompt)
        return int(record["logit"] > 0)

    def bit(key):
        if type(env[key]) is not int:
            raise ValueError("bit required")
        return env[key]

    for i, (dst, op, *args) in enumerate(nodes):
        if dst in env:
            raise ValueError("duplicate output")
        if op in ("place", "read"):
            source, role, mode = args
            s = env[source]
            if not isinstance(s, tuple):
                raise ValueError("scene required")
            name = dict(zip(("claim", "trace", "noise"), names))[role]
            if op == "place":
                value = move(s, name, mode)
            else:
                if mode == "exact":
                    value = dict(s)[name]
                else:
                    if mode == "fresh":
                        p = ask(s, name)
                    elif mode == "bare":
                        p = facts(s) + f">>> {name}\n"
                    else:
                        prior, prefix = transcript[mode]
                        if prior != s:
                            raise ValueError("shared history needs identical facts")
                        p = prefix + ask([], name)
                    value = query(p)
                    transcript[dst] = s, p + str(value) + "\n"
        elif op == "different":
            a, b, backend = args
            u, v = bit(a), bit(b)
            if backend == "exact":
                value = u ^ v
            elif backend == "smol":
                value = query(wire(u, v))
            elif backend == "literal":
                value = query(ask([], f"{u} ^ {v}"))
            elif backend == "selector" and selector is not None:
                value = selector(u, v, 1-v)
            else:
                raise ValueError("unknown or absent receiver")
        elif op == "stop" and i == len(nodes)-1:
            flag, agree, disagree = args
            return dict(answer=[agree, disagree][bit(flag)], state=env, prompts=calls)
        else:
            raise ValueError("unknown operation or premature stop")
        env[dst] = value
    raise ValueError("missing stop")
