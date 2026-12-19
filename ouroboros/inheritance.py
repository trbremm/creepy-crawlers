"""Ouroboros experiment. Infer contact candidates, then test fresh descendants."""
import hashlib
from itertools import combinations, product
import json
import random
import subprocess

from mendel import ouro_english as dna
from pandora.eat import ROOT, SEEDS
from .intake import Memory, tokens

# This side is the world. The fitter receives opaque integer lists only.
NAMES = "moth fish bird frog crab seal ant fox owl".split()
CUES = ("never", "always")
VOCAB = NAMES + "rat cat bat bee the that near and sees follows sleeps moves watches rests beside a swims under".split() + list(CUES)


def school():
    for name,verb,adverb in product(["rat","cat","bat","bee"],["sleeps","moves"],CUES):
        yield f"The {name} {adverb} {verb}"
    for left,right in product(CUES,repeat=2):
        yield f"The rat that the cat {left} sees {right} sleeps"
        yield f"The bee {left} moves and the bat {right} sleeps"
        yield f"The cat that the bat near the bee {left} follows {right} moves"


def infer(rows):
    """The supplied bias is one balanced deposit/release system per sentence."""
    memory = Memory()
    for row in rows:
        memory.absorb(row)
    freq = memory.roots[0].counts
    # Must appear in every short sample. Use the same context memory to
    # enumerate actual immediate predecessors for possible contact inhibition.
    for inlet in sorted(set.intersection(*(set(row) for row in rows))):
        previous = memory.roots[1].next.get(inlet)
        for pair in combinations(sorted(set(freq)-{inlet}),2):
            for veto in [None]+(list(previous.counts) if previous else []):
                if veto in pair or veto==inlet:
                    continue
                card=dna.write(inlet,pair,veto,1)
                if all(balanced(card,row) for row in rows):
                    yield card
                    yield dna.write(inlet,pair,veto,-1)


def balanced(card,row):
    depth=0
    for i,pin in enumerate(row):
        if pin in (card["inlet"],card["extra"].get("inlet")) and (
                not i or row[i-1] not in (card["veto"],card["extra"].get("veto"))):
            depth+=1
        if pin in card["pair"]:
            depth-=1
        if depth<0 or depth>dna.DEPTH:
            return False
    return depth==0


def extend(card,rows):
    """Minimal new receptor. Ambiguous changes stay outside the inherited card."""
    if all(balanced(card,x) for x in rows):
        return card
    used={card["inlet"],card["veto"],*card["pair"],*card["extra"].values()}
    fits=[]
    for role in ("inlet","veto"):
        if role in card["extra"]:
            continue
        for pin in set().union(*map(set,rows))-used:
            candidate=dict(card,extra={**card["extra"],role:pin})
            if all(balanced(candidate,x) for x in rows):
                dna.grow(candidate)
                fits.append(candidate)
    if len(fits)!=1:
        raise ValueError(f"{len(fits)} possible repairs, need more evidence")
    return fits[0]


def enriched(card,encode):
    rows=[encode(t) for t in school()]
    for group in [["The bat beside the cat never sleeps","The bee beside the rat always moves"],
                  ["A rat never sleeps","A bee always moves"]]:
        rows.extend(map(encode,group))
        card=extend(card,rows)
    return card


def worker(card,**job):
    board=dna.grow(card)
    assert dna.recover(board)==card
    paths=["ouroboros/inheritance.mjs","volumes/ouro_inheritance.mjs","volumes/ouro_reflex.mjs",
           "volumes/voice.mjs","volumes/ouro_temporal.mjs"]
    return json.loads(subprocess.check_output(
        ["node","--permission",*["--allow-fs-read="+p for p in paths],paths[0]],
        input=json.dumps(dict(board=board,**job),allow_nan=False).encode(),cwd=ROOT,timeout=90))


def alphabet(seed):
    rng=random.Random(seed)
    addr=dict(zip(VOCAB,rng.sample(range(dna.WIDTH),len(VOCAB))))
    def encode(text):
        return [addr[w] for w in tokens(text)]
    return addr,encode,[[addr["never"],-1],[addr["always"],1]]


def hatch(seed):
    addr,encode,lessons=alphabet(seed)
    rows=[encode(t) for t in school()]
    cards=list(infer(rows))
    probe=encode("The rat that the cat never sees always sleeps")
    probes=[[probe,addr["rat"]]]
    # These two isolated groundings are held constant in both worlds.
    selected={}
    for card in cards:
        response=worker(card,lessons=lessons,probes=probes)["answers"][0]
        selected.setdefault(response,[]).append(card)
    if set(selected)!={-1,1} or any(len(group)!=1 for group in selected.values()):
        raise ValueError(f"unresolved candidates {len(cards)}, by answer {[(k,len(v)) for k,v in selected.items()]}")
    return addr,encode,lessons,{k:v[0] for k,v in selected.items()}


def cases():
    # Gold order is specified by the generator independently of the reader.
    for n in (3,4,5):
        names=NAMES[:n]
        for marks in product(CUES,repeat=n):
            def clause(subjects,labels):
                return (" that ".join("the "+w for w in subjects)+" "+
                        " ".join(w+" watches" for w in labels[:-1])+" "+labels[-1]+" rests")
            for split in (n,n-1):
                text=clause(names[:split],marks[:split])
                if split<n:
                    text+=" and "+clause(names[split:],marks[split:])
                gold=marks[:split][::-1]+marks[split:]
                for i,q in enumerate(names):
                    yield ("deep" if split==n else "mixed",text,q,gold[i],marks[i],marks[::-1][i])
    for a,b in product(CUES,repeat=2):
        for prep in ("near","beside","under"):
            text=f"the moth that the bird {prep} the fish {a} follows {b} rests"
            for q,v in [("moth",b),("bird",a),("fish",None)]:
                yield prep,text,q,v,None,None
    for a,b,c in product(CUES,repeat=3):
        text=f"the moth that the fish {a} follows {b} watches the bird that the frog {c} sees"
        for q,v in [("moth",b),("fish",a),("bird",None),("frog",c)]:
            yield "object",text,q,v,None,None
    for determiner in ("the","a"):
        for v in CUES:
            yield "single",f"{determiner} fox {v} swims","fox",v,None,None


def study(seed):
    addr,encode,lessons,cards=hatch(seed)
    rows=list(cases())
    probes=[[encode(text),addr[q]] for _,text,q,*_ in rows]
    sign={"never":-1,"always":1,None:None}
    child=worker(cards[1],lessons=lessons,probes=probes)
    cuts=["intact","birth","hold","ear","lexical","inhibition"]
    outputs=worker(cards[1],saved=child["state"],probes=probes,cuts=cuts)
    assert outputs["intact"]==child["answers"]
    outputs["twin"]=worker(cards[-1],saved=child["state"],probes=probes,cuts=["intact"])["intact"]
    evolved=enriched(cards[1],encode)
    outputs["evolved"]=worker(evolved,lessons=lessons,probes=probes)["answers"]
    assert all(all(x is None for x in outputs[k]) for k in ("birth","hold","ear","lexical"))
    summary={}
    for group in dict.fromkeys(r[0] for r in rows):
        ids=[i for i,row in enumerate(rows) if row[0]==group]
        def score(key,which=3):
            return sum(outputs[key][i]==sign[rows[i][which]] for i in ids)
        result=dict(n=len(ids),hit=score("intact"),twin=score("twin"),noVeto=score("inhibition"),expanded=score("evolved"))
        if group in ("deep","mixed"):
            result.update(twinWorld=score("twin",4),reverse=sum(rows[i][3]==rows[i][5] for i in ids))
        summary[group]=result
    inverse={p:w for w,p in addr.items()}
    gene=cards[1]
    description=[inverse[gene["inlet"]],sorted(inverse[p] for p in gene["pair"]),
                 inverse.get(gene["veto"]),gene["direction"]]
    for key in ("deep","mixed"):
        group=summary[key]
        assert group["hit"]==group["expanded"]==group["twinWorld"]==group["n"]==248
    assert summary["mixed"]["reverse"]==124
    assert summary["near"]["hit"]==12 and summary["near"]["noVeto"]==2
    assert summary["object"]["hit"]==32
    assert summary["beside"]["hit"]==summary["under"]["hit"]==2
    return dict(seed=seed,contacts=description,extension={k:inverse[v] for k,v in evolved["extra"].items()},
                sha256=hashlib.sha256(json.dumps(gene,sort_keys=True).encode()).hexdigest(),
                scores=summary)


def example(text,subject,expanded=False,swap=False,source=None):
    """Cold reconstruction with a stable sensor alphabet and just two lexical lessons."""
    if source:
        from pathlib import Path
        if expanded or swap:
            raise ValueError("use an intact exported card by itself")
        addr,encode,lessons=alphabet(SEEDS[0])
        card=json.loads(Path(source).read_text(encoding="utf-8-sig"))
        dna.grow(card)
    else:
        addr,encode,lessons,cards=hatch(SEEDS[0])
        card=cards[-1 if swap else 1]
        if expanded:
            card=enriched(card,encode)
    pieces=tokens(text)
    q=tokens(subject)
    if len(q)!=1 or len(pieces)>120:
        raise ValueError("use a one-token subject and at most 120 tokens")
    unseen=set(pieces+q)-set(addr)
    free=sorted(set(range(dna.WIDTH))-set(addr.values()))
    if len(unseen)>len(free):
        raise ValueError(f"only {len(free)} fresh addresses available")
    addr.update(zip(sorted(unseen),free))
    trial=[[encode(text),addr[q[0]]]]
    saved=worker(card,lessons=lessons,probes=[])["state"]
    result=worker(card,saved=saved,probes=trial,cuts=["intact","hold","inhibition"])
    return {k:{-1:"never",1:"always",None:"unresolved"}[value[0]] for k,value in result.items()}


def express(targets,swap=False):
    """Supply the frame. Only the regrown pupil evaluates the cue placements."""
    addr,encode,lessons,cards=hatch(SEEDS[0])
    card=cards[-1 if swap else 1]
    sentences=[f"The moth that the bird {a} follows {b} rests and the fox {c} swims"
               for a,b,c in product(CUES,repeat=3)]
    subjects=("moth","bird","fox")
    probes=[[encode(s),addr[w]] for s in sentences for w in subjects]
    saved=worker(card,lessons=lessons,probes=[])["state"]
    replies=worker(card,saved=saved,probes=probes,cuts=["intact","hold"])
    assert all(v is None for v in replies["hold"])
    options={}
    for i,text in enumerate(sentences):
        signs=replies["intact"][3*i:3*i+3]
        key=tuple({-1:"never",1:"always"}[s] for s in signs)
        if key in options:
            raise ValueError("ambiguous expression")
        options[key]=text+"."
    return options[tuple(targets)]


def run(args):
    if args.from_card and (not args.sentence or args.express or args.card):
        raise ValueError("supply --sentence and --subject with --from-card")
    if args.express:
        print(express(args.express,args.swap))
    elif args.sentence or args.subject:
        if not (args.sentence and args.subject):
            raise ValueError("supply both --sentence and --subject")
        print(json.dumps(example(args.sentence,args.subject,args.expanded,args.swap,args.from_card)))
    elif args.card:
        _,encode,_,cards=hatch(SEEDS[0])
        card=cards[-1 if args.swap else 1]
        print(json.dumps(enriched(card,encode) if args.expanded else card,indent=2))
    else:
        for seed in SEEDS:
            print(json.dumps(study(seed)),flush=True)
