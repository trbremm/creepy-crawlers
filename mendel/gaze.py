"""A shared fixation value contact across the remembered pen locations."""
from . import ink_eye, cajal


def write(seed):
    return dict(format="gaze-v1",body=ink_eye.focus(seed),rank=cajal.branching(seed),
                capacity=64,rate=.35,explore=.25)


def grow(g):
    if cajal.canonical(g)!=cajal.canonical(write(g["rank"]["seed"])):
        raise ValueError("unapproved gaze")
    rank=cajal.grow(g["rank"])
    rank["gene"]=dict(rank["gene"],initial_report=0,verdict_rate=g["rate"],
                      exploration=g["explore"])
    return dict(gene=g,body=ink_eye.grow(g["body"]),rank=rank)
