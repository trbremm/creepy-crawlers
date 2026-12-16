"""Persistent two-ended source for the existing Frankenbolt dialect."""
from dataclasses import dataclass
from . import frankenbolt as dna


@dataclass(frozen=True)
class Strand:
    # Each tuple is written from the origin towards its free end.
    left: tuple = ()
    right: tuple = ()

    def sites(self):
        sites = {0: ("format", "frankenbolt-v1")}
        for direction, arm in ((-1, self.left), (1, self.right)):
            sites.update((direction*i, entry) for i, entry in enumerate(arm, 1))
        return sites

    def extend(self, direction, word, value):
        if direction not in (-1, 1) or word == "format":
            raise ValueError("Invalid origin or direction")
        dna.write(**{word: value})
        if any(name == word and i*direction < 0 for i, (name, _) in self.sites().items()):
            raise ValueError("Already expressed on the other arm")
        entry = ((word, value),)
        return (Strand(self.left+entry, self.right) if direction < 0
                else Strand(self.left, self.right+entry))

    def express(self):
        # The outermost occurrence on each arm is expressed.
        card = dict(self.sites().values())
        dna.grow(card)  # requires a complete card and exact readback
        return card


def founder():
    base = dna.write()
    strand = Strand()
    for i, name in enumerate(("cloud", "plasticity", "eligibility_ms", "contraction",
                              "recovery_ms", "yield_strain", "diffusion", "drive_mps")):
        strand = strand.extend((-1, 1)[i%2], name, base[name])
    return strand

