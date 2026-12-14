"""Deployment from frozen genes, without teacher labels in the read path."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json

from .grow import HERE, phenotype, save
from .probe import child, original
from .late import register, runner, teach
from .test import load
from .value import Shelf, equipment, territory
from .witness import machine, write


def inherited():
    raw = (HERE/"witness_genes.json").read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!="c3dbc21dc923a1d1402478c0151be0904cf68d874fe5feef77384666902a88f6":
        raise ValueError("unrecognized reader")
    g = json.loads(raw)
    decoder,cost = phenotype(g["decoder"],"ab")
    return g["orientation"],decoder,cost


def test(s,choose,tag,decoder):
    counts = Counter(shelves=1)
    for cue in (1,3):
        side = choose(cue,1)
        assert choose(cue,0)==2
        read = write(s,cue,tag)
        unchanged = write(s,cue,0)
        restored = write(s,cue,tag)
        for q in range(4):
            pair,flag,hit = read(q)
            guess = decoder[flag,hit]
            assert restored(q)==(pair,flag,hit)
            assert pair==s.routes[side^flag]
            # Independent scoring from here on.
            _,old_winners = s.read(s.write(2),q)
            _,forced = s.read(s.write(side),q)
            miss = int(q not in forced)
            assert hit==int(q in old_winners)
            assert guess==miss
            counts["cases"]+=1
            counts["paid_hits"]+=hit
            counts["forced_hits"]+=1-miss
            counts["tap_cut_errors"]+=decoder[0,hit]!=miss
            counts["orientation_cut_errors"]+=decoder[unchanged(q)[1:]]!=miss
            if flag:
                # Downstream fault after the gate. Route back to the default.
                failed = int(q in s.execute(s.routes[side]))
                assert failed==0 and decoder[flag,failed]==miss
                counts["faults"]+=1
    return counts


class PortShelf(Shelf):
    """Isolate the register by supplying a pre-indexed three-way split."""
    def __init__(self,cols):
        self.cols = cols
        self.gates,_,self.small,self.large = equipment()
        self.routes = ((0,1),(0,2))


def main():
    tag,decoder,cost = inherited()
    choose = child()
    old,new,complete = Counter(),Counter(),Counter()
    for s in original():
        old.update(test(s,choose,tag,decoder))
    for bg in (42,153):
        bank = territory(bg,(0,1,2,4),range(4),range(8))
        for perm in permutations(range(4)):
            cols = tuple(tuple(col[i] for i in perm) for col in bank)
            normal,cut = (fn(cols) for fn in equipment()[1])
            if normal==cut:
                new["same_route"]+=1
                continue
            new.update(test(Shelf(cols),choose,tag,decoder))
    # Supply two routes directly at the storage port. This tests the join in isolation.
    for roles in permutations(range(4)):
        for flips in product((0,1),repeat=3):
            cols = tuple(tuple(int(i==r)^f for i in range(4))
                         for r,f in zip(roles,flips))+((0,0,0,0),)*5
            complete.update(test(PortShelf(cols),choose,tag,decoder))
    assert new["shelves"] and complete["cases"]==1536
    report = dict(earlier=old,fresh=new,port=complete,reader_steps=machine(tag)[3],
                  untapped_steps=runner(register(teach(equipment()[0])[0],load()))[2],decoder_steps=cost)
    print(report)
    save(HERE/"witness_transfer.json",report)


if __name__=="__main__":
    main()
