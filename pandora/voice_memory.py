"""Hardware identity and shape checks for the additive Mendel organ."""
import math
from mendel.voice import grow, write
from .roam import ROOT, digest
from .seam_births import core_command


def equipped(name, state):
    board = grow(write(name))
    core = "voice_" + name
    board["voice_runtime"] = digest([core_command(core)[-1],
                                      (ROOT/"volumes/voice.mjs").read_text(encoding="utf-8-sig")])
    g = board["voice"]
    sizes = dict(x=math.prod(g["shape"]), v=math.prod(g["shape"]), load=len(g["edges"]))
    if "voice" not in state:
        raise ValueError("Missing voice memory")
    for key, n in sizes.items():
        values = state["voice"][key]
        if (not isinstance(values, list) or len(values) != n or
                not all(type(v) in (float, int) and math.isfinite(v) and
                        (key != "load" or v >= 0) for v in values)):
            raise ValueError("Invalid voice memory")
    return core, board
