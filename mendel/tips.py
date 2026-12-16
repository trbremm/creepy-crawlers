"""Experimental scoped duplications of the founder's plasticity word."""
from .middle_out import founder
from . import frankenbolt as dna


class Compiler:
    def __init__(self, faces):
        self.origin = founder()
        self.board = dna.grow(self.origin.express())
        self.allowed = set((faces.sum(0) == 0).nonzero()[0].tolist())
        bonds = [set(edge[:2]) for edge in self.board["bonds"]]
        self.near = {i: sorted(j for j in self.allowed if i != j and bonds[i] & bonds[j])
                     for i in self.allowed}

    def compile(self, arms):
        # Both endpoints have the same vocabulary. One copy per site per arm.
        if len(arms) != 2:
            raise ValueError("two ends required")
        loci = {}
        for direction, arm in zip((-1, 1), arms):
            if not arm or any(type(i) is not int or i not in self.allowed for i in arm):
                raise ValueError("invalid locus")
            if len(set(arm)) != len(arm):
                raise ValueError("duplicate on one arm")
            for n, (a, b) in enumerate(zip(arm, arm[1:]), 5):
                if b not in self.near[a]:
                    raise ValueError("broken seam")
                loci[direction*n] = b
        seams = [(i, j) for i, a in loci.items() for j, b in loci.items()
                 if i < j and abs(i-j) > 1 and (a == b or b in self.near[a])]
        return loci, seams

    def card(self, arms):
        self.compile(arms)
        return dict(format="frankenbolt-tips-v1", parent=self.origin.express(),
                    word="plasticity", arms=[list(a) for a in arms])

    def read(self, card):
        if self.card(card["arms"]) != card:
            raise ValueError("invalid inheritance")
        return [list(a) for a in card["arms"]]

