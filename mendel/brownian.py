"""Seeded variation within the existing curious T1 dialect."""
from random import Random
from . import curious


def draw(seed):
    card = curious.write()
    if seed is not None:
        rng = Random(seed)
        card["founder"] = curious.dna.write(
            cloud=rng.randint(1, 3), recovery_ms=rng.randint(100, 900),
            plasticity=rng.random(), diffusion=rng.uniform(0, 6),
            drive_mps=rng.uniform(.02, .08))
        card["exploration"].update(habituation=rng.uniform(0, 6),
                                   renewal_s=rng.uniform(.5, 10))
    return card
