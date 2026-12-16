"""Separate interpreter and bounded follow-up probes. Assertions required."""
import json
from itertools import product, permutations
from random import Random
from pathlib import Path
from basis.language import compile_bit, run

root = Path(__file__).parent
read = lambda name: json.loads((root/(name+".json")).read_text())
word, trials, results = map(read, ("word","trials","results"))
bits = (0,1)
tables = list(product(bits,repeat=2))


def compile_table(name):
    board = compile_bit(word[name], ["x"], word["language"])
    return tuple(run(board, [(0,),(1,)]))


s,r,b,w = map(compile_table, ("speaker","listener","stranger","adapter"))
assert [r[s[x]] for x in bits] == [0,1]
assert [r[b[x]] for x in bits] == [1,0]
assert [r[w[b[x]]] for x in bits] == [0,1]
assert results["tower"]["injuries"] == [4,4,0,0]
assert all(t[3:5]==[2,2] for t in results["tower"]["turnover"])


def hits(t):
    return sum(t[2+t[x]] == x for x in bits)


def replay(start,seed,limit,neutral,shuffled=None):
    state = list(start)
    log = [hits(state)]
    value = shuffled[0] if shuffled else log[0]
    for i in range(1,limit+1):
        if value == 2:
            break
        seed = (1664525*seed+1013904223)&0xffffffff
        j = seed//1073741824
        state[j] ^= 1
        log.append(hits(state))
        new = shuffled[i] if shuffled else log[-1]
        if new < value or (not neutral and new == value):
            state[j] ^= 1
        else:
            value = new
    return state,log


dev = word["development"]
assert replay(sum(dev["start"],[]),dev["seed"],dev["limit"],dev["ties"])[0] == list(s+r)
rng = Random(180)
sham = 0
for mode in ("strict","neutral"):
    for pair,seed,final,score,last in trials[mode]:
        start = sum(pair,[])
        actual,log = replay(start,seed,64,mode=="neutral")
        assert actual == sum(final,[]) and hits(actual)==score
        if mode=="neutral" and hits(start)<2:
            rng.shuffle(log)
            sham += hits(replay(start,seed,len(log)-1,True,log)[0])==2

# Each colony knows a local bit. Its partner must compute parity with its own.
tower = {}
for name,adapter in {"direct":bits,"mirror":w,"zero":(0,0),"one":(1,1)}.items():
    tower[name] = [sum((receiver[adapter[sender[x]]]^y)==(x^y)
                       for x,y in product(bits,repeat=2))
                   for sender,receiver in ((s,b),(b,r))]
assert tower["mirror"]==[4,4] and tower["direct"]==[0,0]
# One rewarded example presumes a permutation. A constant can match it too.
possible = [t for t in tables if r[t[0]]==0]
assert len(possible)==2 and len({r[t[1]] for t in possible})==2
# Observer sees balanced messages, then anchored observations and actions.
hyp = list(product(tables,repeat=2))
counts = [len(hyp)]
for test in (lambda a,c: sorted(a)==[0,1],lambda a,c:a[0]==1,
             lambda a,c:c[1]==0,lambda a,c:c[0]==1):
    hyp = [(a,c) for a,c in hyp if test(a,c)]
    counts.append(len(hyp))
assert hyp==[(s,r)]
# Learn which single bit to send from two features under different needs.
needs = {}
for target in ((0,0,1,1),(0,1,0,1),(0,1,1,0)):
    needs[str(target)] = [code for code in product(bits,repeat=4)
                          if any(tuple(t[i] for i in code)==target for t in tables)]
# Full words are two bits. Train on 00,01,10 only. Count all perfect completions.
def holdout(encoders,decoders):
    winners = [d[e[3]] for e,d in product(encoders,decoders)
               if [d[e[x]] for x in range(3)]==[0,1,2]]
    return [winners.count(i) for i in range(4)]


free = list(product(range(4),repeat=4))
rails = [tuple(2*a[x]+c[y] for x,y in product(bits,repeat=2))
         for a,c in product(tables,repeat=2)]
out = dict(shuffled_perfect=sham, tower=tower, hypotheses=counts, needs=needs,
           free=holdout(free,free),permutation=holdout(permutations(range(4)),permutations(range(4))),
           rails=holdout(rails,rails))
print(out)
path = root/"controls.json"
if path.exists():
    assert json.loads(path.read_text()) == json.loads(json.dumps(out))
else:
    path.write_text(json.dumps(out,indent=2)+"\n",newline="\n")
