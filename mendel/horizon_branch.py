"""Enumerate equal-budget sibling proposals on a validated designer grid."""
from itertools import combinations, permutations


def branches(shape, choose):
    materials, structures = shape
    for subset in combinations(range(1,materials),3):
        start = [(0,0)] + [(i,0) for i in subset]
        best,_ = choose(start)
        for a,b in permutations(range(1,structures),2):
            prefix = start + [(best,a)]
            yield prefix, (best,b), (0,b)
