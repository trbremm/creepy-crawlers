"""Remove a resource that is usually hidden in the leaves."""
from .build import emit
from .language import compile_bit, rows, run, search


def test(table, literals=(0,1)):
    shelf = {"gate":table}
    found, tries = search(shelf,"abc",5,literals=literals)
    for mask, (_,tree,_) in found.items():
        p = compile_bit(tree,"abc",shelf)
        assert list(run(p,rows(3)))==[(mask>>i)&1 for i in range(8)]
    return dict(coverage=len(found),tries=tries,max_calls=max(x[0] for x in found.values())),set(found)


if __name__=="__main__":
    small = {}
    for n in (2,4):
        for bits in rows(n):
            key = "".join(map(str,bits))
            small[key] = test(key)[0]
    best = max(v["coverage"] for v in small.values())
    print(best,[k for k in small if small[k]["coverage"]==best])
    controls = {}
    for leaves in [(),(0,),(1,),(0,1)]:
        record, masks = test("01010011",leaves)
        controls[str(leaves)] = record
        if not leaves:
            assert all((m&1)==0 and m>>7 for m in masks)
    print(controls)
    emit("limits.json",dict(single_gate=small,selector_literals=controls))
