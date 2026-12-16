"""Two fixed Mendel descendants for Pandora. No shared state."""
from . import aster, curious, effort


def write_yang():
    return dict(format="yang-v1", parent=aster.write(), bands=6, width=.55, sensory_load=.25)


def yang(gene=None):
    if gene is None:
        gene = write_yang()
    if gene != write_yang():
        raise ValueError("Invalid Yang genome")
    board = aster.grow(gene["parent"])
    board["aster"]["pace"] = {k:gene[k] for k in ("bands","width","sensory_load")}
    return board


def yin():
    board = effort.grow(effort.write())
    card = curious.write()
    card["exploration"]["habituation"] = 6.
    board["body"]["exploration"] = curious.grow(card)["body"]["exploration"]
    return board
