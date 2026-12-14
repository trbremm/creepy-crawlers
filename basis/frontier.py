"""One fixed three-input table, ordered trees, two free constants."""
from itertools import permutations
import json
from .build import ROOT, emit, promote
from .language import search, rows, compile_bit, run


def orbit(key):
    permuted = {''.join(key[4*r[i]+2*r[j]+r[k]] for r in rows(3))
                for i,j,k in permutations(range(3))}
    return permuted | {''.join(str(1-int(v)) for v in x[::-1]) for x in permuted}


def sweep():
    counts = {}
    winners = {}
    for bits in rows(8):
        table = ''.join(map(str,bits))
        arm = {"digit":table}
        found,tries = search(arm,"abc",3)
        counts[table] = [sum(cost<=i for cost,_,_ in found.values()) for i in range(4)]
        if len(found)==256:
            for mask,(_,tree,_) in found.items():
                p = compile_bit(tree,"abc",arm)
                assert list(run(p,rows(3)))==[(mask>>i)&1 for i in range(8)]
            winners[table] = dict(tries=tries,coverage=counts[table],
                                  examples={k:found[m][1] for k,m in
                                            zip(("pick","sum","carry","reset"),(202,150,232,84))})
    assert max(x[2] for x in counts.values())==200
    assert len(winners)==12 and set(winners)==orbit("00101001")|orbit("10011010")
    return winners


if __name__=="__main__":
    winners = sweep()
    print(len(winners),winners["00101001"],winners["10011010"])
    emit("frontier.json",winners)
    # Construct the first winner from the previously frozen shelf.
    shelf,_ = promote()
    tree = ["pick","c",["both","a","b"],["xor","a","b"]]
    digit = "".join(map(str,run(compile_bit(tree,"abc",shelf),rows(3))))
    assert digit==min(winners)
    emit("extended.json",dict(shelf,digit=digit))
    (ROOT.parent/"docs/basis/digit.js").write_text(
        "globalThis.SHELF.digit = "+json.dumps(digit)+";\n",encoding="utf8")
