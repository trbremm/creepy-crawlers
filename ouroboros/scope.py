"""Synthetic public replay of address-sensitive reading. No private memory input."""
import json
import random
import subprocess
from collections import Counter
from itertools import product

from mendel import ouro_scope
from .intake import tokens
from .reflex import MODS, VERBS, WORDS, ROOT, SEEDS, worker


def dispatch(board, frozen, jobs):
    paths = ["ouroboros/scope.mjs", "volumes/ouro_scope.mjs", "volumes/ouro_reflex.mjs",
             "volumes/voice.mjs", "volumes/ouro_temporal.mjs"]
    return json.loads(subprocess.check_output(
        ["node", "--permission", *["--allow-fs-read="+p for p in paths], paths[0]],
        input=json.dumps(dict(board=board,reflex=frozen,jobs=jobs), allow_nan=False).encode(),
        cwd=ROOT, timeout=120))


def study(seed):
    board = ouro_scope.grow(ouro_scope.write())
    rng = random.Random(seed)
    addr = dict(zip(WORDS,rng.sample(range(board["brain"]["outcome"]),len(WORDS))))
    addr.update(zip(["and","today","here","now","while","again",",","(",")"],
                    sorted(set(range(board["brain"]["outcome"]))-set(addr.values()))))

    def encode(text):
        return [addr[w] for w in tokens(text)]

    lessons = list(product(MODS,VERBS,["dax","bep","lun","tor"],["vim","nal","pel","zan"]))
    rng.shuffle(lessons)
    examples = [([[v,1] for v in encode(f"{s} {m} {v} {o}")],-1 if m=="never" else 1)
                for m,v,s,o in lessons]
    frozen = worker(board["brain"],[dict(train=examples,mode="adaptive")])[0]

    def pair(subjects, verbs, positive, reverse, gap, join, lead=False):
        mods = ["never",positive][::(-1 if reverse else 1)]
        clauses = []
        for s,m,v in zip(subjects,mods,verbs):
            phrase = f"{m} {s}" if lead else f"{s} {gap} {m}"
            clauses.append(f"{phrase} {v} nal")
        x = encode(f" {join} ".join(clauses))
        return [(x,addr[s],-1 if m=="never" else 1) for s,m in zip(subjects,mods)]

    train = []
    for pos,reverse,gap,join in product(MODS[1:],range(2),["","today"],["and","but"]):
        train.extend(pair(["dax","bep"],["contains","holds"],pos,reverse,gap,join))
    rng.shuffle(train)
    shuffled = [(x,q,y) for (x,q,_),y in zip(train,rng.sample([y for _,_,y in train],len(train)))]
    modes = ["multi","single","shuffled"]
    weights = dict(zip(modes,dispatch(board,frozen,[
        dict(mode=m,train=shuffled if m=="shuffled" else train) for m in modes])))
    groups = {}
    for name,gap,lead in [("new","",False),("delay","here now",False),("front","",True)]:
        groups[name] = []
        for pos,reverse in product(MODS[1:],range(2)):
            groups[name].extend(pair(["rue","sol"],["includes","stores"],pos,reverse,gap,"while",lead))
    groups["long"] = []
    for pattern in product(["also","never"], repeat=3):
        names = ["rue","sol","kip"]
        x = encode(" while ".join(f"{s} {m} includes tam" for s,m in zip(names,pattern)))
        groups["long"].extend((x,addr[s],-1 if m=="never" else 1) for s,m in zip(names,pattern))
    groups["nested"] = []
    for pos,reverse in product(MODS[1:],range(2)):
        a,b = [pos,"never"][::(-1 if reverse else 1)]
        x = encode(f"rue, while sol {b} includes tam, {a} stores nal")
        groups["nested"].extend((x,addr[s],-1 if m=="never" else 1)
                                for s,m in (("rue",a),("sol",b)))
    def independent(names, verbs, join, embedded, extra=""):
        rows = []
        left,right = names
        v,w = verbs
        for a,b in product(["never","also"],repeat=2):
            text = (f"{left}, {join} {right} {extra} {b} {w} tam, {a} {v} nal" if embedded
                    else f"{left} {a} {v} nal {join} {right} {b} {w} tam")
            rows.extend((encode(text),addr[s],-1 if m=="never" else 1)
                        for s,m in ((left,a),(right,b)))
        return rows
    extra = independent(["dax","bep"],["contains","holds"],"and",False)
    extra += independent(["dax","bep"],["contains","holds"],"but",True)
    correction = extra*12
    rng.shuffle(correction)
    weights["continued"] = dispatch(board,frozen,[dict(mode="multi",saved=weights["multi"],
                                                       train=correction)])[0]
    weights["grow"] = dispatch(board,frozen,[dict(mode="grow",saved=weights["multi"],
                                                 train=correction)])[0]
    weights["pruned"] = weights["grow"]
    held = (["rue","sol"],["stores","includes"],"while")
    groups["crossed"] = independent(*held,True)
    groups["stretched"] = independent(*held,True,"here now")
    groups["plain"] = independent(*held,False)
    groups["brackets"] = []
    for x,q,y in groups["crossed"]:
        xx = x.copy()
        for mark in ("(",")"):
            xx[xx.index(addr[","])] = addr[mark]
        groups["brackets"].append((xx,q,y))
    records = [(g,x,q,y) for g,rows in groups.items() for x,q,y in rows]
    exam = [(x,q) for g,x,q,y in records]
    exam += [(encode("rue never includes tam"),addr["sol"]),
             (encode("rue never includes tam but rue also stores tam"),addr["rue"])]
    modes += ["continued","grow","pruned","old","near","mirror","split"]
    jobs = [dict(mode=m,exam=exam,saved=weights.get(m,weights["multi"])) for m in modes]
    answers = dispatch(board,frozen,jobs)
    assert dispatch(board,frozen,[jobs[0],jobs[4]]) == [answers[0],answers[4]]
    print("extra branches",len(weights["grow"]["branches"]))
    result = {}
    for mode,replies in zip(modes,answers):
        assert replies[-2:]==[None,None]
        counts = Counter()
        for (g,x,q,y),value in zip(records,replies):
            counts[g] += int(value*y>0)
        result[mode] = list(counts.values())
    assert result["multi"] == [12,12,12,22,6,4,3,8,4]
    assert result["continued"] == [12,6,12,24,12,8,8,8,8]
    assert result["grow"] == [12,12,12,24,12,8,6,8,4]
    assert result["split"] == [0]*len(groups)
    assert result["pruned"][4:6] == [6,4]
    assert len(weights["grow"]["branches"]) == 3
    return result


def run():
    print("new/12 delay/12 front/12 long/24 nested/12 crossed/8 stretched/8 plain/8 brackets/8")
    for seed in SEEDS:
        print(seed,study(seed))


if __name__=="__main__":
    run()
