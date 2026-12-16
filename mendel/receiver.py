"""Experimental paired material recipe. The seam connects matching points."""
from .material import write, grow, say_back


def pair(source):
    return dict(format="pressure-pair-v1", source=source, receiver=write(source["seed"]),
                seam="corresponding-xyz", step=.02, stiffness=1., yield_fraction=.25)


def develop(recipe):
    if recipe != pair(recipe["source"]):
        raise ValueError("Invalid pair or undeclared field")
    source, receiver = (grow(recipe[k]) for k in ("source","receiver"))
    if say_back(receiver)!=recipe["receiver"] or source["geometry"]!=receiver["geometry"]:
        raise ValueError("Misaligned material addresses")
    return source,receiver
