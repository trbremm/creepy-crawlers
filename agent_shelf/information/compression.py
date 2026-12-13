"""Replay saved replies, or --run in a new directory via the local hive server."""
from pathlib import Path
import json, random, sys, time
HOME = Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent/"routing"))
from collect import collect

SYSTEM = "Use only the supplied evidence. Give only the requested answer."
Q = ("Who got faster, by how many ms, and what was their final time in ms? "
     "Reply NAME SAVED FINAL. Use UNKNOWN for any missing value.")
modes = ("raw","saved","compact")
cases = {}
for k in "KTFBJR":
    rows = (HOME/"handoff"/(k+".txt")).read_text().splitlines()[1:]
    cases[k] = [(n,int(a),int(b)) for n,a,b in (s.split() for s in rows)]
for i,seed in enumerate((137,173,211)):
    rng = random.Random(seed)
    names = rng.sample(["Zoe","Sam","Dan","Ada","Amy","Tom"],3)
    start = rng.randint(70,85)
    gap = rng.randint(4,17)
    for j in range(2):
        cases["ACDEGH"[2*i+j]] = [(n,start,start-gap if p==(i+j)%3 else start)
                                   for p,n in enumerate(names)]
cases["shift"] = [(n,a+5,b+5) for n,a,b in cases["A"]]

def payload(rows,mode):
    if mode=="raw":
        return "Name before after (ms)\n"+"\n".join(f"{n} {a} {b}" for n,a,b in rows)
    assert len({a for n,a,b in rows})==1
    base = f"All start at {rows[0][1]} ms.\n" if mode=="compact" else ""
    return base+"Name saved (ms)\n"+"\n".join(f"{n} {a-b}" for n,a,b in rows)

def prompts(_):
    for k,rows in cases.items():
        for m in modes:
            if k!="shift" or m=="compact":
                yield k+"-"+m,payload(rows,m)+"\n"+Q,None

forced = "--format" in sys.argv
grammar = r'''root ::= name " " number " " (number | "UNKNOWN")
name ::= [A-Z] [a-z] [a-z]
number ::= [0-9] [0-9]? [0-9]?'''
def selected(split):
    for key,prompt,_ in prompts(split):
        if not forced or key.split("-")[0] not in "KTFBJR":
            yield key,prompt,None

folder = HOME/("compression-format" if forced else "compression")
if "--run" in sys.argv:
    folder = HOME/("compression-"+str(time.time_ns()))
    print(folder,flush=True)
    t = time.monotonic()
    collect(folder,["one"],selected,systems=[SYSTEM],role_grammars=(grammar,) if forced else None)
    print("seconds",time.monotonic()-t)
elif len(sys.argv)>1 and not forced:
    folder = Path(sys.argv[1])
for key,prompt,_ in selected(None):
    d=json.loads((folder/(key+"-0.json")).read_text())
    assert d.get("grammar")== (grammar if forced else None)
    assert prompt in d["prompt"] and SYSTEM in d["prompt"]
    print(key,repr(d["raw"]))

# Send the first time verbatim. Predict each remaining time equals it.
# A one bit exception marker allows any other seven-bit value to follow.
def encode(values):
    base,*tail = values
    assert len(tail)==5 and all(0<=x<128 for x in values)
    return f"{base:07b}"+''.join("0" if x==base else f"1{x:07b}" for x in tail)

def decode(bits):
    out = [int(bits[:7],2)]
    pos = 7
    for _ in range(5):
        exception = bits[pos]=="1"
        pos += 1
        out.append(int(bits[pos:pos+7],2) if exception else out[0])
        pos += 7*exception
    assert pos==len(bits)
    return out

def rebuild(text):
    start,header,*lines = text.splitlines()
    base = int(start.split()[3])
    return [(n,base,base-int(s)) for n,s in (line.split() for line in lines)]

assert payload(cases["A"],"saved")==payload(cases["shift"],"saved")
for k,rows in cases.items():
    values = [v for n,a,b in rows for v in (a,b)]
    bits = encode(values)
    assert decode(bits)==values and rebuild(payload(rows,"compact"))==rows
    assert len(bits)==19
assert len(encode([70,69,71,68,72,67]))==47
for group in (("ACDEGH",) if forced else ("KTFBJR","ACDEGH")):
    print(group)
    for m in modes:
        first,strict,amount,final,leader,multi,lengths = [],[],[],[],[],[],[]
        for k in group:
            data=json.loads((folder/(k+"-"+m+"-0.json")).read_text())
            lines=data["raw"].strip().splitlines()
            words=lines[0].split() if lines else []
            (n,a,b),=[row for row in cases[k] if row[1]>row[2]]
            target=[n,str(a-b),"UNKNOWN" if m=="saved" else str(b)]
            lengths.append(len(payload(cases[k],m)))
            multi.append(len(lines)>1)
            leader.append(words[:1]==[n])
            amount.append(words[:2]==target[:2])
            final.append(words[2:3]==target[2:])
            first.append(words==target)
            strict.append(data["raw"].split()==target)
        print(m,"chars",sum(lengths),"multi/name/both/final/first/strict",
              *map(sum,(multi,leader,amount,final,first,strict)),
              "strict pairs",sum(x and y for x,y in zip(strict[::2],strict[1::2])))


# Two reversible, equal-overhead predictors on the previously recorded flash data.
events=json.loads((HOME.parents[1]/"cog/results/learn_close.json").read_text())
seeds=(31,67,109)
tails=(0,1,10)
alarms={(s,t,q):next(r["alarm"] for r in events[f"{s}-tail-{t}"] if r["q"]==q)
        for s in seeds for t in tails for q in (1,.99)}

def stream(table,axis):
    # Both sides know the order and predictor. No fitted values are shared.
    groups = [[table[s,t,q] for s in seeds] for t in tails for q in (1,.99)] if axis=="seed" else [
              [table[s,t,q] for t in tails] for s in seeds for q in (1,.99)]
    bits=""
    for a,b,c in groups:
        bits+=f"{a:07b}"
        for previous,x in ((a,b),(b,c)):
            bits+="0" if previous==x else f"1{x:07b}"
    pos=0
    decoded=[]
    for i in range(6):
        triplet=[int(bits[pos:pos+7],2)]
        pos+=7
        for j in range(2):
            new=bits[pos]=="1"
            pos+=1
            triplet.append(int(bits[pos:pos+7],2) if new else triplet[-1])
            pos+=7*new
        decoded.append(triplet)
    assert pos==len(bits) and decoded==groups
    return len(bits)

mixed=alarms.copy()
for q in (1,.99):
    mixed[67,1,q],mixed[67,10,q]=alarms[67,10,q],alarms[67,1,q]
for label,table in (("original",alarms),("relabeled",mixed)):
    print(label,"literal, predict across seeds, across exposure",
          7*len(table),stream(table,"seed"),stream(table,"exposure"))
    for s in seeds:
        print(s,[table[s,t,1]-table[s,t,.99] for t in tails])
