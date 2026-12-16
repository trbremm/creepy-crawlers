"""The offline, fixed-anatomy rolling body. Only inherited parameters cross this boundary."""
import json
from pathlib import Path
from . import material
from volumes.material import Tissue

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "genome"


def words():
    registry = json.loads((FOLDER / "words.json").read_bytes())
    return {r["path"]: r for r in registry["words"] if r["dialect"] == "frankenbolt"}


def write(**changes):
    card = json.loads((FOLDER / "frankenbolt.json").read_bytes())
    card.update(changes)
    rules = words()
    if card.keys() != rules.keys() or card["format"] != "frankenbolt-v1":
        raise ValueError("Invalid inherited words")
    for k, v in card.items():
        if k != "format":
            rule = rules[k]
            if type(v) not in ((int,) if rule["type"] == "int" else (float, int)) or not rule["min"] <= v <= rule["max"]:
                raise ValueError(k)
    return card


def grow(card):
    if write(**card) != card:
        raise ValueError("Incomplete genome")
    recipe = material.write(card["cloud"], **{k: card[k] for k in
                            ("plasticity", "yield_strain", "contraction", "diffusion")})
    board = material.grow(recipe)
    tissue = Tissue(board)
    board["bonds"] = [list(edge) for edge in zip(tissue.i.tolist(), tissue.j.tolist(), tissue.original.tolist())]
    board["body"] = dict(version=1, receptors=["light", "velocity", "acceleration"],
                         effector="rolling velocity", need="retain mobility",
                         tag=card["eligibility_ms"]/1000, recovery=card["recovery_ms"]/1000,
                         drive=card["drive_mps"])
    if say_back(board) != card:
        raise ValueError("Different inherited properties")
    return json.loads(json.dumps(board, allow_nan=False))


def say_back(board):
    recipe = material.say_back(board)
    body = board["body"]
    params = recipe["material"].copy()
    params.pop("clearance")
    return dict(format=f"frankenbolt-v{body['version']}", cloud=recipe["seed"],
                eligibility_ms=round(body["tag"]*1000), recovery_ms=round(body["recovery"]*1000),
                drive_mps=body["drive"], **params)


def check():
    card = write()
    base = grow(card)
    for k, r in words().items():
        if k == "format":
            continue
        variant = write(**{k: r["max"] if card[k] == r["min"] else r["min"]})
        if grow(variant) == base:
            raise ValueError(f"Silent word {k}")
    return "Frankenbolt trial dialect passed single-word compilation and readback"

