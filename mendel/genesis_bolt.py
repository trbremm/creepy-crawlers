"""A differential motor and a missing lexical contact on Genesis."""
from . import genesis, cajal


def write(parent, absent=()):
    return dict(format="genesis-bolt-v1", parent=parent, absent=list(absent),
                body=dict(substeps=6, gain=44, drive=.24, recall=2.4))


def grow(card):
    parent, absent = card["parent"], card["absent"]
    if (cajal.canonical(card) != cajal.canonical(write(parent, absent)) or
            any(type(x) is not int or not 0 <= x < 24 for x in absent)
            or len(set(absent)) != len(absent)):
        raise ValueError("Invalid body or inlet")
    mesh = genesis.grow(parent)
    if genesis.audit(parent, mesh) != parent["contacts"]:
        raise ValueError("Contact drift")
    edges = mesh["lexical"]["edges"]
    edges[-24:] = [e for e in edges[-24:] if e[0] not in absent]
    return dict(mesh=mesh, body=dict(card["body"]))


def restore(card, cue):
    # Only an originally validated spring can be reinstated.
    grow(card)
    if type(cue) is not int or cue not in card["absent"]:
        raise ValueError("No matching gap")
    return write(card["parent"], [x for x in card["absent"] if x != cue])
