"""One optional inhibitory contact on an existing temporal sheet."""
import math
from . import ouro_temporal


def write(source=None, destination=None, *, motor=None):
    return dict(format="event-contact-v1", sheet=ouro_temporal.write(), motor=motor,
                contact=None if source is destination is None else [source, destination])


def grow(gene):
    if (type(gene) is not dict or set(gene) != {"format", "sheet", "contact", "motor"}
            or gene["format"] != "event-contact-v1"):
        raise ValueError("Invalid event contact gene")
    board = ouro_temporal.grow(gene["sheet"])
    pair = gene["contact"]
    if pair is not None:
        if (type(pair) is not list or len(pair) != 2 or
                any(type(i) is not int or not 0 <= i < 4 for i in pair)):
            raise ValueError("Invalid contact endpoints")
        board["inhibition"] = list(pair)
    motor = gene["motor"]
    if motor is not None:
        if (type(motor) is not list or len(motor) != 12 or
                any(type(w) not in (int, float) or not -8 <= w <= 8 or
                    not math.isfinite(w) for w in motor)):
            raise ValueError("Invalid motor projection")
        board["motor"] = list(motor)
    return board
