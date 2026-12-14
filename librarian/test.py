"""Frozen consumers, bounded evaluation. See README for the pin and replay."""
from itertools import combinations, permutations
from hashlib import sha256
from collections import Counter
import json

from scavenger import transfer as st, grow as sg
from scavenger.shelf import find
from .grow import expand, HERE, BASE, consumer, phenotype, join, paths, order, save, rows


def load():
    p = HERE/"method.json"
    assert p.stat().st_size < 4096
    raw = p.read_bytes().replace(b"\r\n",b"\n")
    assert sha256(raw).hexdigest()=="cc4abd582c62a38376e0af495a2d78cc82b9b77ca9dc636deccf907727509ab3"
    m = json.loads(raw)
    assert m["tree"]==join(m["split"],m["change"],m["pins"])
    return m


def bits(n):
    return tuple((n>>i)&1 for i in range(8))


def temporal(n):
    # Ordered read of previous two ticks and current input.
    def lower(seq, pins):
        if len(set(seq))==1:
            return seq[0]
        k = len(seq)//2
        return ["pick",pins[0],lower(seq[k:],pins[1:]),lower(seq[:k],pins[1:])]
    return dict(t="x",u="~t",y=lower(bits(n),["~u","~t","x"]))


def qualify(genome, n):
    p = sg.network(genome,"x",BASE)
    pred = tuple(list(st.stream(p,"x",w))[-1] for w in st.WORDS)
    # Independent shift-register reference, evaluate every prefix at a longer horizon.
    for w in st.EVAL:
        address = 0
        for b,y in zip(w,st.stream(p,"x",w),strict=True):
            address = (2*address+b)%8
            assert y == (n>>address)&1
    assert pred==bits(n)
    return pred,len(p["steps"])


def rebuild(events):
    # Only three observable signals + decision, no trained weights or cell boundaries.
    return sg.observe_gate(events)


def arms(m):
    useful,_ = phenotype(m["tree"],"abcd")
    link,_ = phenotype(m["link"],"ab")
    split,_ = phenotype(m["split"],"ab")
    blank = dict.fromkeys(useful,0)
    cut,_ = phenotype(join(m["split"],m["change"],[(0,1),(2,3),(0,0)]),"abcd")
    observed = [(tuple(split[x[i],x[j]] for i,j in m["pins"]),y) for x,y in useful.items()]
    copy = rebuild(observed)
    pasted,_ = phenotype(join(m["split"],copy["tree"]),"abcd")
    # Scavenger reconstructs the second organ directly from the 4 observable outputs.
    recovered = sg.extract("".join(map(str,link.values())),"ab")
    again = sg.compiled(recovered)
    assert again==link and pasted==useful
    save(HERE/"copy.json",dict(events=observed,copy=copy,link=recovered))
    return dict(zero=(blank,None), material=(blank,None), first=(useful,None),
                method=(useful,link), restored=(pasted,again), substitute=(useful,split),
                cut=(cut,link), misleading=({x:1-y for x,y in useful.items()},link),
                shuffled=(useful,link), fixed=(blank,None))


def layouts(cols, policies):
    for name,(useful,link) in policies.items():
        idx = order(cols,useful,link)
        if name=="shuffled":
            idx = [(i+1)%len(cols) for i in idx]
        if name=="fixed":
            idx.reverse()
        yield name,idx


def score(logs):
    return [int(len(p[-1][2])==1) for p in logs]


def compare(groups, policies, gates):
    stats = {k:Counter() for k in policies}
    examples = {}
    for key,cols in groups:
        for name,idx in layouts(cols,policies):
            logs = paths(cols,idx,gates)
            wins = score(logs)
            stats[name].update(targets=4,correct=sum(wins),queries=sum(map(len,logs)),
                               ties=4-sum(wins),one=sum(len(p)==1 for p in logs))
            for j,path in enumerate(logs):
                assert j in path[-1][2]
            if name=="zero":
                before = (key,cols,idx,logs)
            if name=="method":
                diff = sum(wins)-sum(score(before[-1]))
                examples.setdefault(str(diff),[before,idx,logs])
            if name in ("restored","substitute"):
                assert logs==method
            if name=="method":
                method=logs
    return dict(stats=stats,examples=examples)


def shifted(banks):
    for bg,bank in banks.items():
        for perm in permutations(range(4)):
            for offset in range(8):
                cols = list(zip(*(bank[i] for i in perm)))
                yield (bg,perm,offset),cols[offset:]+cols[:offset]


def audit(words, groups, policies, gates):
    # Operational result ends at path. Truth and the eight-address sweep are outside it.
    stats, history = {}, {}
    for name in ("zero","method"):
        counts = Counter()
        events = []
        for g in groups:
            cols = [tuple(words[j][i] for j in g) for i in range(8)]
            idx = dict(layouts(cols,policies))[name]
            for k,world in enumerate(words):
                trace = sg.trial([cols[i] for i in idx],lambda j:world[idx[j]],gates)
                live = trace[-1][2]
                proposal = g[live[0]] if len(live)==1 else None
                label = "inside" if k in g else "outside"
                counts[label]+=1
                counts[label+"_queries"]+=len(trace)
                conflict = []
                if proposal is not None:
                    counts[label+"_unique"]+=1
                    unused = [i for i in range(8) if i not in {idx[j] for j,_,_ in trace}]
                    conflict = [i for i in unused if gates[2][world[i],words[proposal][i]]]
                    assert bool(conflict)==(k!=proposal)
                    counts[label+"_refuted"]+=bool(conflict)
                    counts[label+"_extra"]+=unused.index(conflict[0])+1 if conflict else len(unused)
                events.append([g,k,idx,trace,proposal,conflict])
        stats[name]=counts
        history[name]=events
    save(HERE/"audit.json",history)
    return stats


def builder(m):
    # Verbatim construction returned by the independent reader.
    tree = ["change",["split",["split","a","e"],["split","b","f"]],
                     ["split",["split","a","e"],["split","c","g"]],
                     ["split",["split","a","e"],["split","d","h"]]]
    lang = {k:r["table"] for k,r in m["language"]["gates"].items()}
    test,cost = phenotype(tree,"abcdefgh",lang)
    for x,y in test.items():
        first,second = x[:4],x[4:]
        assert y==int(any((first[i]==first[j])!=(second[i]==second[j])
                          for i,j in combinations(range(4),2)))
    return dict(tree=tree,steps=cost,tests=len(test))


def failure(gates):
    source = json.loads((HERE.parent/"agent_shelf/information/report.json").read_text())
    msg = source["pair"]["routes"]["splitSB"]["message"]
    archive = {"hive":{k:"".join(str((v>>j)&1) for v in msg)
                       for j,k in enumerate(("low","high"))}}
    # Request current input, older two pins are context. Query the archive by behavior.
    want = "".join(str(w[-1]) for w in st.WORDS)
    hits = list(find(archive,want))
    straight = [name for name,pins in hits if pins==(0,1,2)]
    assert straight==["hive.low"]
    rec = sg.extract(archive["hive"]["low"],"abc")
    # Use it to distinguish two cold inputs in a different consumer, a rising-edge reader.
    p = sg.network(dict(t=expand(rec["tree"],{"c":"x"}),y=["pick","~t",0,"x"]),"x",BASE)
    results = [list(st.stream(p,"x",w)) for w in st.EVAL]
    expected = [[int(a<b) for a,b in zip((0,)+w,w)] for w in st.EVAL]
    assert results==expected
    cut = sg.network(dict(t=0,y=["pick","~t",0,"x"]),"x",BASE)
    return dict(message=msg,hits=hits,port=rec,correct=len(results),
                cut=sum(list(st.stream(cut,"x",w))==ref for w,ref in zip(st.EVAL,expected)))


def main():
    m = load()
    policies = arms(m)
    gates = consumer()
    toy = [tuple(map(int,t)) for t in ("0000","1000","0100","0010")]
    control = [score(paths(c,range(4),gates)) for c in (toy,[t[::-1] for t in toy],toy[1:]+toy[:1])]
    assert list(map(sum,control))==[1,1,2]
    base,ps = st.build({})
    assert st.grade(ps)==[[i==j for j in range(8)] for i in range(8)]
    words = list(zip(*base["predictions"]))
    groups = list(combinations(range(8),4))
    original = audit(words,groups,policies,gates)
    masks = {bg:[bg^n for n in (0,3,4,8)] for bg in (0,85,150,255)}
    bodies = {n:temporal(n) for ns in masks.values() for n in ns}
    grown = {n:qualify(body,n) for n,body in bodies.items()}
    banks = {bg:[grown[n][0] for n in ns] for bg,ns in masks.items()}
    save(HERE/"library.json",dict(basis=BASE,inputs="x",cells=bodies,groups=masks,
                                  observations=grown,clock="reset zero, terminal tick three"))
    fresh = compare(shifted(banks),policies,gates)
    # A self shelf. The three neighbours differ from the selected link by one bit.
    link = policies["method"][1]
    bank = [tuple(link.values())]
    for i in range(3):
        table = "".join(str(b^(j==i)) for j,b in enumerate(bank[0]))
        bank.append(tuple(sg.compiled(sg.extract(table,"ab")).values()))
    cols = list(zip(*bank))
    selftest = compare([(0,[cols[i] for i in (0,0,1,2,3)])],policies,gates)
    # Make the actual acquired link the isolated target of the second question.
    other = [bank[0]]
    for i in (0,2,3):
        table = "".join(str(b^(j==i)^(j==1)) for j,b in enumerate(bank[0]))
        other.append(tuple(sg.compiled(sg.extract(table,"ab")).values()))
    alt = list(zip(*other))
    recursive = compare([(1,[alt[i] for i in (0,0,1,2,3)])],policies,gates)
    result = dict(control=control,original=original,fresh=fresh,selftest=selftest,
                  recursive=recursive,builder=builder(m),failure=failure(gates))
    save(HERE/"results.json",result)
    for k,v in result.items():
        print(k,v.get("stats",v) if isinstance(v,dict) else v)


if __name__=="__main__":
    main()
