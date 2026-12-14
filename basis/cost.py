"""Count expanded tree cost. No sharing, even for equal children."""
from .build import BASE, count, emit, flatten, promote
from .language import compile_bit, rows, run, search


def audit():
    shelf, genes = promote()
    direct, _ = search(BASE,"abc",5)
    mixed, _ = search(shelf,"abc",5)
    cheap = set()
    for mask, (_,tree,_) in mixed.items():
        p = compile_bit(tree,"abc",shelf)
        assert list(run(p,rows(3))) == [(mask>>i)&1 for i in range(8)]
        if count(flatten(tree,genes))<=5:
            cheap.add(mask)
    # Every macro expands to a pure NAND tree, and NAND is still available.
    # Therefore the direct enumeration is both upper and lower bound.
    assert cheap <= direct.keys()
    for mask, (_,tree,_) in direct.items():
        assert count(flatten(tree,genes))<=5
        assert list(run(compile_bit(tree,"abc",shelf),rows(3))) == [(mask>>i)&1 for i in range(8)]
    return dict(first_shortest_fits=len(cheap), reranked=len(direct), direct=len(direct),
                rescued=sorted(direct.keys()-cheap))


if __name__=="__main__":
    result = audit()
    print(result)
    emit("cost.json",result)
