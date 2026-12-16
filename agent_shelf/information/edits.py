"""Matched four-bit codes, edited queries and actual forced binary readers."""
from collections import Counter, defaultdict
from itertools import product
import json
import sys
from crossover import bit, index
from single import HOME, infer

WORLDS = list(product(range(2), repeat=4))
QUESTIONS = ("A","B","C","D","AB","BC","CD","repeat","parity")


def answers(x):
    return (*x, *(int(a==b) for a,b in zip(x,x[1:])),
            int(x[:2]==x[2:]), sum(x)%2)


def messages(x,q):
    return dict(raw=x, weight=tuple(map(int,f"{sum(x):04b}")),
                targeted=(answers(x)[q],0,0,0),
                edges=(x[0],*(a^b for a,b in zip(x,x[1:]))))


def edit(x,i):
    return tuple(v^(j==i) for j,v in enumerate(x))


def audit(q, target, edits, code):
    # Compile a majority decoder once per public query and flip index.
    table = defaultdict(Counter)
    examples = {}
    witness = None
    for i,x in product(edits,WORLDS):
        m = messages(x,q)[code]
        y = answers(edit(x,i))[target]
        key = (i,m)
        table[key][y] += 1
        if witness is None and (key,1-y) in examples:
            witness = dict(edit=i, message=m, worlds=[examples[key,1-y],x])
        examples[key,y] = x
    n = len(edits)*16
    policies = {}
    for policy in ("never","ambiguous","always"):
        calls = hits = 0
        for i,x in product(edits,WORLDS):
            counts = table[i,messages(x,q)[code]]
            check = policy=="always" or (policy=="ambiguous" and len(counts)>1)
            calls += 1 + check
            # A second access retrieves all four original digits.
            guess = answers(edit(x,i))[target] if check else int(counts[1]>counts[0])
            hits += guess == answers(edit(x,i))[target]
        policies[policy] = dict(hits=hits,calls=calls,digits=4*calls)
    return dict(n=n, messages=len(table)//len(edits), witness=witness,
                lookup_entries=len(table), policies=policies)


def relays():
    return {name:{code:dict(before=audit(q,q,[-1],code),
                           after=audit(q,q,range(4),code),
                           changed=audit(q,(q+1)%9,range(4),code))
                  for code in messages(WORLDS[0],q)}
            for q,name in enumerate(QUESTIONS)}


def prompt(names,x,expr):
    return "".join(f">>> {k} = {v}\n" for k,v in zip(names,x)) + f">>> print({expr})\n"


def probes():
    for x in WORLDS:
        for mode,expr in (("xor","(A ^ B) ^ (C ^ D)"),("write","1 ^ C ^ D")):
            yield ("single",x,mode),prompt("ABCD",x,expr)
    for names in ("AB","CD"):
        expr = "1 ^ " + " ^ ".join(names)
        for x in WORLDS[:4]:
            pair = x[2:]
            yield (names,pair,None),prompt(names,pair,expr)
            for carried in (0,1):
                yield (names,pair,carried),prompt("X"+names,(carried,*pair),expr)


def routes(data,x):
    a,b = x[:2],x[2:]
    left = bit(data["AB",a,None])
    right = bit(data["CD",b,None])
    return dict(true=(answers(x)[4],answers(x)[6]), split=(left,right),
                serialAB=(left,bit(data["CD",b,left])),
                serialCD=(bit(data["AB",a,right]),right))


def wire(pair,swap,flips):
    a,b = [(2*v-1)*s for v,s in zip(pair,flips)]
    return (b,a) if swap else (a,b)


def combine(a,b):
    return dict(lookup=(a,b),mean=(a+b)/2,difference=(a-b)/2,product=a*b)


def tasks(pair):
    a,b = pair
    return (a^b,b)  # XOR, then XOR after setting the left operand to zero


def joins(data):
    cases = [routes(data,x) for x in WORLDS]
    result = {}
    for swap,flips in product((False,True),product((-1,1),repeat=2)):
        for op in combine(1,1):
            def encode(pair):
                return combine(*wire(pair,swap,flips))[op]
            # Frozen decoder from ideal inputs, choose zero on ties.
            ideal = defaultdict(list)
            for pair in product(range(2),repeat=2):
                ideal[encode(pair)].append(tasks(pair))
            decoder = {m:tuple(int(sum(col)*2>len(col)) for col in zip(*values))
                       for m,values in ideal.items()}
            block = {}
            for route in cases[0]:
                buckets = defaultdict(list)
                hits = [0,0]
                for row in cases:
                    m = encode(row[route])
                    truth = tasks(row["true"])
                    buckets[m].append(truth)
                    for i,y in enumerate(truth):
                        hits[i] += decoder[m][i]==y
                ceiling = [sum(max(Counter(t[i] for t in values).values())
                               for values in buckets.values()) for i in (0,1)]
                block[route] = dict(hits=hits, ceiling=ceiling)
            result[f"{swap}/{flips}/{op}"] = block
    single = [sum(bit(data["single",x,k])==tasks(row["true"])[i]
                  for x,row in zip(WORLDS,cases)) for i,k in enumerate(("xor","write"))]
    return dict(single=single,cases=cases,joins=result)


def replay(folder):
    raw = json.loads((folder/"raw.json").read_text())
    return dict(relays=relays(), readers=joins(index(probes(),raw["records"])))


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    if "--collect" in sys.argv:
        infer([p for _,p in probes()],folder)
    print(json.dumps(replay(folder), indent=2))
