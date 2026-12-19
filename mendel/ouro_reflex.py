"""One symmetric growth law for all word inlets of an isolated Voice bank."""
import json
from . import ouro_meal, voice


def write():
    return dict(format="ouro-reflex-v1", sheet=ouro_meal.write(), ear=voice.write("spark"),
                sample=7, rate=.12, relaxation=.002, maximum=3., decay=.92, persistence=.01)


def grow(card):
    clean = write()
    if json.dumps(clean, sort_keys=True, allow_nan=False) != json.dumps(card, sort_keys=True, allow_nan=False):
        raise ValueError("unvalidated reflex genome")
    sheet = ouro_meal.grow(clean["sheet"])
    mesh = voice.grow(clean["ear"])["voice"]
    return dict(sheet=sheet, mesh=mesh, gene=clean, outcome=len(sheet["sites"])-1)
