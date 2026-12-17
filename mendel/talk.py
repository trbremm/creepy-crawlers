"""Grow a talking organ onto Spark (Yin) or Yang. Declarative genome data only.

Thread "See if interference makes the Spheros invent language" (claude:n0rrc6, 2026-12-16).
The organ is the one from docs/chatter/chatter.mjs: an eye ring x clock driving a voice ring
(pitches + silence, sent as the partner link's top three IR bits), an ear sheet of place-field
points over the heard wave driving a want ring, and one three-factor rule that reads the change
of the shared energy port. The want ring is a motor field: its points sit evenly round the body
and the chosen point's arrow (motor_gain) adds to the founder's own roll arrow inside the
creature. Which point leads to food is learned, never given. No code meanings, no first move.
"""
import json
from . import partners

FORMAT = "talk-organ-v1"
RANGES = dict(pitches=(2, 8), ticks=(1, 4), sectors=(2, 8), ear_grid=(5, 31), ear_span=(.5, 4.),
              ear_width=(.05, 1.), eta_voice=(0., 2.), eta_act=(0., 2.), expectation=(0., .5),
              initial=(0., .1), seed=(1, 2**31-1), want_points=(2, 16), motor_gain=(0., .05))


def write(founder, seed=None, own_copy=False):
    if founder not in ("spark", "yang"):
        raise ValueError("Unknown founder")
    return dict(format=FORMAT, founder=founder, pitches=8, ticks=2, sectors=4,
                ear_grid=15, ear_span=2.1, ear_width=.3, own_copy=bool(own_copy),
                eta_voice=.5, eta_act=.5, expectation=.01, initial=.01, want_points=8, motor_gain=.03,
                seed=seed if seed is not None else (1 if founder == "spark" else 2))


def check(card):
    if not isinstance(card, dict) or card.get("format") != FORMAT:
        raise ValueError("invalid talk dialect")
    if set(card) != set(RANGES) | {"format", "founder", "own_copy"}:
        raise ValueError("unknown developmental word")
    if card["founder"] not in ("spark", "yang") or type(card["own_copy"]) is not bool:
        raise ValueError("founder or own_copy")
    for k, (lo, hi) in RANGES.items():
        v = card[k]
        whole = k in ("pitches", "ticks", "sectors", "ear_grid", "seed", "want_points")
        if type(v) is bool or (whole and type(v) is not int) or (not whole and type(v) not in (int, float)):
            raise ValueError(k)
        if not lo <= v <= hi:
            raise ValueError(k)
    return card


def grow(card):
    check(card)
    board = partners.yin() if card["founder"] == "spark" else partners.yang()
    board["talk"] = json.loads(json.dumps(card))
    if say_back(board) != card:
        raise ValueError("readback mismatch")
    return board


def say_back(board):
    return dict(board["talk"])
