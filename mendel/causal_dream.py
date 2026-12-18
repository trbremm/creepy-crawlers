"""Developmental contract for the four-light Dreamscape investigator."""
from . import voice, cajal


def write(seed=11, delays=1):
    cajal.write(seed)
    if type(delays) is not int or delays not in (1,2):
        raise ValueError("one or two arrival planes required")
    return dict(format="dream-touch-v1", seed=seed, delays=delays,
                lattice=voice.write("spark"), sites=[6,8,16,18],
                clock=5, exit_ticks=3, inhibition=2., salience=.45,
                initial=.15, rate=1., margin=.08)


def paired(seed=11):
    return dict(write(seed),format="dream-touch-pair-v1",threshold=1.,pair_rate=1.)


def grow(g):
    expected=paired(g["seed"]) if g.get("format")=="dream-touch-pair-v1" else write(g["seed"],g["delays"])
    if cajal.canonical(g)!=cajal.canonical(expected):
        raise ValueError("unapproved touch gene")
    return dict(gene=g,mesh=voice.grow(g["lattice"])["voice"],
                inputs=g["sites"],contacts=[100+i for i in g["sites"]],
                outputs=[150+i for i in g["sites"]])


def check(board):
    if cajal.canonical(grow(board["gene"]))!=cajal.canonical(board):
        raise ValueError("touch development drift")
