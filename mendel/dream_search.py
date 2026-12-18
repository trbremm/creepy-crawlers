"""One growth contract for all rooms. No response probabilities."""
from . import causal_dream, cajal


def write(seed):
    return dict(format="dream-search-v1", body=causal_dream.write(seed),
                depth=3, drivers=5, tonic=.001, prior=1)


def grow(g):
    if cajal.canonical(g) != cajal.canonical(write(g["body"]["seed"])):
        raise ValueError("unapproved search gene")
    return dict(causal_dream.grow(g["body"]), search=g)
