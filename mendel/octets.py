"""Experimental fixed alphabet. One complete octet makes one tissue."""
import json
from functools import lru_cache
from types import MappingProxyType
from . import frankenbolt as dna

KEYS = ("cloud", "eligibility_ms", "recovery_ms", "plasticity",
        "yield_strain", "contraction", "diffusion", "drive_mps")
FORMAT = "frankenbolt-octets-v1"


@lru_cache(maxsize=1)
def alphabet():
    base = dna.write()
    return MappingProxyType({f"{letter}={base[key]}": key for letter, key in zip("ABCDEFGH", KEYS)})


def write(reply):
    valid = alphabet()
    if (type(reply) is not list or not 8 <= len(reply) <= 256 or len(reply) % 8
            or any(type(p) is not str or p not in valid for p in reply)):
        raise ValueError("Expected 1 to 32 octets of registered founder pieces")
    return dict(format=FORMAT, pieces=reply.copy())


def read(card):
    if type(card) is not dict or card != write(card.get("pieces")):
        raise ValueError("Invalid octet genome")
    blocks = []
    for i in range(0, len(card["pieces"]), 8):
        chunk = card["pieces"][i:i+8]
        if len(set(chunk)) == 8:
            blocks.append(i//8)
    return blocks


def grow(card):
    blocks = read(card)
    if not blocks:
        raise ValueError("No complete octet")
    names = alphabet()
    boards = []
    for i in blocks:
        chunk = card["pieces"][8*i:8*i+8]
        recipe = dna.write(**{names[p]: json.loads(p.split("=")[1]) for p in chunk})
        board = dna.grow(recipe)
        if dna.say_back(board) != recipe:
            raise ValueError("Tissue readback failed")
        boards.append(board)
    return boards
