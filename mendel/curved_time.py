"""Geometry and pressure constants for the four-level Chorus assay."""
from . import chorus_grow


def write(seed):
    return dict(format="curved-time-v1", slices=4, max_k=2., bandwidth=.22,
                founder=chorus_grow.write(seed=seed, points=240, episodes=8, babble=384))


def grow(card):
    if card != write(card["founder"]["seed"]):
        raise ValueError("Invalid curved-time genome")
    return dict(chorus_grow.grow(card["founder"]), geometry=card)
