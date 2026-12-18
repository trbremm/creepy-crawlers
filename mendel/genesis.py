"""Checked contact overlay for the existing Voice spring interpreter."""
from collections import Counter
from . import voice, cajal


def write(targets):
    return dict(format="noun-contacts-v1", mesh=voice.write("spark"), contacts=list(targets))


def grow(card):
    if type(card) is not dict or set(card) != {"format","mesh","contacts"}:
        raise ValueError("Unexpected genome field")
    rows = card["contacts"]
    if (card["format"] != "noun-contacts-v1" or type(rows) is not list or len(rows) != 24
            or any(type(i) is not int or not 50 <= i < 75 for i in rows)
            or sorted(Counter(rows).values()) != [6]*4 or cajal.canonical(card["mesh"]) != cajal.canonical(voice.write("spark"))):
        raise ValueError("Expected 24 opaque afferents to four six-member patches")
    mesh = voice.grow(card["mesh"])["voice"]
    # One ordinary long spring per lexical link. No per-parent dynamics.
    mesh["edges"].extend([p, q, 1, 0] for p,q in enumerate(rows))
    return dict(lexical=mesh, ordinary=voice.grow(card["mesh"])["voice"])


def audit(card, mesh):
    if grow(card) != mesh:
        raise ValueError("Growth drift")
    return [edge[1] for edge in mesh["lexical"]["edges"][-24:]]
