"""Rebuild experimental shelves from a pinned, local, declarative artifact."""
import json
from hashlib import sha256
from itertools import permutations
from .grow import HERE, BASE, grammar, table, compile_bit, rows

DIGEST = "9037ee28b7b9d341161c0d91e83681f9e99c892d56ca0b06a684f65795ed8873"


def grow():
    # Allow only the measured version. No arbitrary code, recursion or import from a genome.
    path = HERE/"v1.json"
    if path.stat().st_size > 8192:
        raise ValueError("oversized")
    raw = path.read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("unknown version")
    v = json.loads(raw)
    shelves = {"base":dict(BASE), "survey":{}, "method":{}}
    ancestry = {}

    def add(group, name, rec, basis):
        used = set()

        def trace(tree):
            if isinstance(tree,list):
                used.add(tree[0])
                for child in tree[1:]:
                    trace(child)
        trace(rec["tree"])
        inputs = rec["inputs"]
        p = compile_bit(rec["tree"],inputs,basis)
        bits = table(p,len(inputs))
        if bits != rec["observed"]:
            raise ValueError("bad reconstruction")
        shelves[group][name] = bits
        ancestry[group+"."+name] = sorted(used)

    for rec in v["shelf"]["attempts"]:
        if "tree" in rec:
            add("survey", rec["port"], rec, dict(BASE,**shelves["survey"]))
    for word in v["shelf"]["gates"]:
        if shelves["survey"][word]!=v["shelf"]["gates"][word]:
            raise ValueError(word)
    add("method","split",v["frozen"]["pair"],BASE)
    add("method","ask",v["copy"],BASE)
    if grammar(shelves["method"])!=v["maker"]:
        raise ValueError("language changed")
    return shelves, ancestry


def find(shelves, bits, archived=()):
    """All compatible pin permutations in the one-tick bit dialect."""
    if len(bits) not in (2,4,8) or set(bits)-set("01"):
        raise ValueError("complete bit tables only")
    n = len(bits).bit_length()-1
    for group,gates in shelves.items():
        for name,value in gates.items():
            key = group+"."+name
            if len(value)!=len(bits) or key in archived:
                continue
            for order in permutations(range(n)):
                translated = "".join(value[sum(x[j]<<(n-i-1) for i,j in enumerate(order))]
                                     for x in rows(n))
                if translated == bits:
                    yield key,order


if __name__=="__main__":
    shelves, ancestry = grow()
    print(ancestry)
    for bits in ("01010011","0110","01000011"):
        print(bits,list(find(shelves,bits)))
    assert ("survey.g3",(0,2,1)) in find(shelves,BASE["pick"])
    assert ancestry["survey.g1"] == ["g9","pick"]
    assert {k for k,_ in find(shelves,"0110",{"survey.g9"})} == {"method.split"}
