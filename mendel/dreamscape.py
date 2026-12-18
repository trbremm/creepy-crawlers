"""Dreamscape memory budget for a single overnight run. No preallocation."""
from . import aster_resonance, aster_survival, aster_turtles

READERS = {m.__name__.split(".")[-1]: m for m in
           (aster_resonance, aster_survival, aster_turtles)}
# 480 rounds of 180 ticks fit with room for a partial night on resume.
LIMIT = 131072


def yang_card():
    from . import partners
    return dict(format="dreamscape-yang-v1", parent=partners.write_yang(),
                sleep=dict(capacity=180, budget=8))


def grow_yang(card):
    import json
    from . import partners
    if json.dumps(card, sort_keys=True, allow_nan=False) != json.dumps(yang_card(), sort_keys=True):
        raise ValueError("Invalid Dreamscape Yang genome")
    return dict(partners.yang(card["parent"]), sleep=dict(card["sleep"]))


def write(name):
    return dict(format="dreamscape-memory-v1", reader=name,
                parent=READERS[name].write(), capacity=LIMIT)


def grow(card):
    if not isinstance(card, dict) or not isinstance(card.get("reader"), str):
        raise ValueError("Invalid memory card")
    name = card["reader"]
    if name not in READERS or card != write(name) or type(card["capacity"]) is not int:
        raise ValueError("Invalid memory genome")
    board = READERS[name].grow(card["parent"])
    board["resonance"]["capacity"] = LIMIT
    return board


def sleep_card(name):
    return dict(format="dreamscape-sleep-v1", parent=write(name),
                summary="delay-10" if name == "aster_resonance" else "log-64")


def grow_sleeper(card):
    if not isinstance(card, dict) or "parent" not in card:
        raise ValueError("Invalid sleep card")
    board = grow(card["parent"])
    if card != sleep_card(card["parent"]["reader"]):
        raise ValueError("Invalid sleep genome")
    board["resonance"]["summary"] = card["summary"]
    return board
