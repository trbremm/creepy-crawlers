"""Bounded developmental card for an experimental English address reader."""
import json
from . import ouro_reflex

WIDTH = 35
DEPTH = 8


def write(inlet, pair, veto, direction, extra=None):
    return {"format":"ouro-english-1","founder":ouro_reflex.write(),"layers":DEPTH,
            "inlet":inlet,"pair":sorted(pair),"veto":veto,"direction":direction,"extra":extra or {}}


def grow(card):
    if type(card) is not dict:
        raise ValueError("invalid strand")
    inlet, pair, veto, direction = (card.get(k) for k in ("inlet","pair","veto","direction"))
    if type(pair) is not list or len(pair)!=2 or type(direction) is not int or direction not in (-1,1):
        raise ValueError("invalid contacts")
    extra=card.get("extra")
    if type(extra) is not dict or set(extra)-{"inlet","veto"}:
        raise ValueError("invalid auxiliary contact")
    pins = [inlet,*pair,*extra.values()]+([] if veto is None else [veto])
    if not all(type(p) is int and 0<=p<WIDTH for p in pins) or len(set(pins))!=len(pins):
        raise ValueError("invalid address")
    clean = write(inlet,pair,veto,direction,extra)
    if json.dumps(clean,sort_keys=True)!=json.dumps(card,sort_keys=True,allow_nan=False):
        raise ValueError("unvalidated English genome")
    brain = ouro_reflex.grow(clean["founder"])
    assert brain["outcome"] == WIDTH
    return dict(brain=brain,layers=DEPTH,inlet=inlet,contacts=pair,inhibitor=veto,
                orientation=direction,extra=extra.copy())


def recover(board):
    return write(board["inlet"],board["contacts"],board["inhibitor"],board["orientation"],board["extra"])
