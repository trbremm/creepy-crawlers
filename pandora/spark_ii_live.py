"""Separate opt-in Spark II lineage. Stage only from an exact episodic parent."""
import json
from pathlib import Path
from mendel import spark_ii as gene
from . import spark_live as previous
from .roam import digest, load, reconnect
from .seam_births import worker

HOME = previous.HOME.parent / "spark-ii-01"


def verified(path, name, genome):
    doc = load(path)
    checksum = doc.pop("checksum")
    if digest(doc) != checksum or doc["core"] != name or doc["genome"] != genome:
        raise ValueError("Invalid lineage")
    return doc, checksum


def stage(path):
    card = gene.write()
    doc, parent = verified(path, "spark_episodic", card["parent"])
    original, expected = verified(previous.HOME/"yin-live.json", "spark_adaptive", card["parent"]["parent"])
    if doc["parent"] != expected or doc["body"] != original["body"]:
        raise ValueError("Stale episodic parent")
    with worker("spark_ii") as grow:
        state = grow(gene.grow(card), doc["state"], [])["state"]
    if {k:v for k,v in state.items() if k != "inquiry"} != doc["state"]:
        raise ValueError("Migration changed existing tissue")
    child = dict(doc, core="spark_ii", genome=card, parent=parent, state=state)
    HOME.mkdir(exist_ok=True)
    with (HOME/"seed.json").open("x", encoding="utf-8") as out:
        json.dump(dict(child, checksum=digest(child)), out, allow_nan=False)


def initial(address):
    path = HOME/"yin-live.json"
    card = gene.write()
    board = gene.grow(card)
    doc, checksum = verified(path if path.exists() else HOME/"seed.json", "spark_ii", card)
    if doc["body"] != address:
        raise ValueError("Wrong Yin")
    state = reconnect(doc["state"])
    state["adaptive"]["sheet"].update(prev=None, last=None, trail=[])
    state["adaptive"]["strain"] = [0.]*len(board["bonds"])
    # The body may have been carried. Start local odometry from a new origin.
    # Completed session maps remain in the separate session checkpoints.
    state.pop("inquiry")
    return board, state, checksum


def volume(address, folder):
    return previous.session(address, folder, HOME, initial, gene, "spark_ii", "spark_ii_stream")


if __name__ == "__main__":
    import sys
    stage(Path(sys.argv[1]))
