"""Private opt-in upgrade from a finished Spark II session. No Bluetooth I/O."""
import json
from mendel import spark_ii1 as gene
from . import spark_ii_live as parent
from .roam import digest, reconnect
from .seam_births import worker

HOME = parent.HOME.parent / "spark-ii1-01"


def stage():
    card = gene.write()
    source = parent.HOME/"yin-live.json"
    original = source.read_bytes()
    doc, checksum = parent.verified(source, "spark_ii", card["parent"])
    # The old coordinate frame and saturated sums remain in the parent file.
    prior = {k:v for k,v in doc["state"].items() if k != "inquiry"}
    with worker("spark_ii1") as build:
        state = build(gene.grow(card), prior, [])["state"]
    if {k:v for k,v in state.items() if k not in ("alignment","inquiry")} != prior:
        raise ValueError("Parent tissue changed")
    if source.read_bytes() != original:
        raise ValueError("Concurrent parent change")
    child = dict(doc, core="spark_ii1", genome=card, parent=checksum, state=state)
    HOME.mkdir(exist_ok=True)
    with (HOME/"seed.json").open("x", encoding="utf-8") as out:
        json.dump(dict(child, checksum=digest(child)), out, allow_nan=False)


def initial(address):
    path = HOME/"yin-live.json"
    card = gene.write()
    board = gene.grow(card)
    doc, checksum = parent.verified(path if path.exists() else HOME/"seed.json", "spark_ii1", card)
    if doc["body"] != address:
        raise ValueError("Wrong Yin")
    state = reconnect(doc["state"])
    state["adaptive"]["sheet"].update(prev=None, last=None, trail=[])
    state["adaptive"]["strain"] = [0.]*len(board["bonds"])
    for key in ("alignment", "inquiry"):
        state.pop(key)
    return board, state, checksum


def volume(address, folder):
    return parent.previous.session(address, folder, HOME, initial, gene, "spark_ii1", "spark_ii1_stream")


if __name__ == "__main__":
    stage()
