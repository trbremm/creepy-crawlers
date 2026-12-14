"""Two late challenges. Neither changes the shelf."""
from itertools import product
from agent_shelf.prompt_ops.retention import census
from .build import emit, promote
from .language import compile_bit, network, rows, run, search
from .check import trace


def decoders(shelf):
    found, _ = search(shelf,"ab",5)
    assert len(found)==16
    tables = {}
    for mask, (_,tree,_) in found.items():
        p = compile_bit(tree,"ab",shelf)
        tables[mask] = tuple(run(p,rows(2)))
    kept = {}
    for code in product(range(4),repeat=4):
        outputs = {tuple(table[x] for x in code):mask for mask,table in tables.items()}
        if (0,1,1,0) in outputs:
            kept["".join(map(str,code))] = [outputs[(0,1,1,0)],outputs.get((0,1,0,1))]
    both = sum(pair[1] is not None for pair in kept.values())
    original = census()
    assert (len(kept),both)==(original["difference"],original["difference_and_reset"])
    return dict(difference=len(kept),reset=both,genes={k:v[1] for k,v in found.items()},choices=kept)


def edit(shelf):
    # Constant clamping a source acts on every wire leaving that source.
    outputs = {}
    for share,cut in product((False,True),repeat=2):
        cells = {"outside":0 if cut else "c"}
        if not share:
            cells["inside"] = "c"
        cells["answer"] = ["xor","outside",["both","a",["xor","b","outside" if share else "inside"]]]
        p = network(cells,"abc",shelf)
        outputs[share,cut] = [y["answer"] for y in trace(p,[dict(zip("abc",row)) for row in rows(3)])]
    assert outputs[True,False]==outputs[False,False]==list(map(int,shelf["pick"]))
    diff = [x for x,u,v in zip(rows(3),outputs[True,True],outputs[False,True]) if u!=v]
    assert diff == [(1,0,1),(1,1,1)]
    # Cut just the outer edge, leaving its shared source alive.
    edge = network({"source":"c","answer":["xor",0,["both","a",["xor","b","source"]]]},"abc",shelf)
    local = [y["answer"] for y in trace(edge,[dict(zip("abc",row)) for row in rows(3)])]
    assert local==outputs[False,True]
    return dict(different=diff,edge=local,shared=outputs[True,True],copies=outputs[False,True])


if __name__=="__main__":
    shelf,_ = promote()
    d,e = decoders(shelf),edit(shelf)
    print(d["difference"],d["reset"],e)
    emit("edits.json",dict(decoders=d,clamp=e))
