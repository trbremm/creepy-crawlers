"""Genesis #280. Run python -B -m pandora.genesis --out NEW_FOLDER."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time

from mendel import genesis as dna
from mendel import chomsky as parser
from .cajal_school import ROOT


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(",",":"), allow_nan=False)


def sha(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()


class Live:
    def __enter__(self):
        files = ["pandora/genesis_worker.mjs","volumes/genesis.mjs","volumes/voice.mjs"]
        self.p = subprocess.Popen(["node","--permission", *["--allow-fs-read="+f for f in files],
                                   files[0]], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, encoding="utf8")
        return self

    def __call__(self,op,value=None,option=None):
        self.p.stdin.write(dump(dict(op=op,value=value,option=option))+"\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def __exit__(self, typ, val, tb):
        self.p.stdin.close()
        self.p.stdout.close()
        if self.p.wait(timeout=10) and typ is None:
            raise RuntimeError("Live receiver failed")


def layout(seed):
    src = json.loads((ROOT/"genesis/slice.json").read_bytes())["families"]
    r = random.Random(seed)
    ports = r.sample(range(24),24)
    hubs = r.sample(range(50,75),4)
    links, manifest = [None]*24, []
    for h,f in enumerate(src):
        members = r.sample(f["members"],6)
        for k,m in enumerate(members):
            cue = ports[6*h+k]
            links[cue] = hubs[h]
            manifest.append(dict(parent=f["parent"]["id"], node=m["id"], cue=cue,
                                 site=hubs[h], exam=k>=4))
    return manifest, dna.write(links)


def scene(cue, start):
    return dict(cue=cue, start=start, direction=1 if start==0 else -1)


def interface():
    # The parser itself does not authorize lexical content.
    try:
        parser.grow(dict(parser.write(),contacts=[50]))
    except ValueError:
        pass
    else:
        raise AssertionError("Parser accepted undeclared genome")
    manifest,card=layout(11)
    for bad in [dict(card,policy=True),dna.write([50]*24),dna.write(card["contacts"][:-1])]:
        try:
            dna.grow(bad)
        except ValueError:
            continue
        raise AssertionError("Unchecked genome")
    with Live() as live:
        for mode in ("original","single"):
            if mode=="single":
                c,d=manifest[0]["cue"],manifest[6]["cue"]
                t=card["contacts"]
                t[c],t[d]=t[d],t[c]
            board=dna.grow(card)
            assert dna.audit(card,board)==card["contacts"]
            live("grow",board)
            events=[scene(x,0) for x in range(24)]
            for clock,cut in [(3,False),(4,False),(4,True)]:
                rows=live("exam",events,dict(detail=True,clock=clock,cut=cut))
                for i,row in enumerate(rows):
                    active=[k+50 for k,v in enumerate(row["wave"]) if v]
                    expected=[card["contacts"][i]] if clock==4 and not cut else []
                    assert active==expected,(clock,cut,i,active,expected)
                    assert row["pick"] is None
    print("Validated 48 contacts, early read, physical cut, zero bias and invalid cards.")



def exchange(rows, a, b):
    result=rows.copy()
    result[a],result[b]=result[b],result[a]
    return result


def summarize(events, outputs, truth):
    correct=[row["pick"]==y for row,y in zip(outputs,truth,strict=True)]
    return dict(picks=[r["pick"] for r in outputs], right=sum(correct),
                silent=sum(r["loads"]==[0,0] for r in outputs),
                tied=sum(r["loads"][0]==r["loads"][1] for r in outputs),
                members=[all(correct[i:i+2]) for i in range(0,len(events),2)])


def teach(live, lessons, freeze=False):
    records=[]
    for event,y in lessons:
        # The answer is withheld from the process until the two ports are read.
        decision=live("predict",event)
        live("reveal",[int(y==0),int(y==3)],freeze)
        records.append(decision)
    return records


def reference(experience, events, group):
    # Explicit comparisons have no path to the live worker.
    votes={}
    for e,y in experience:
        votes.setdefault(group[e["cue"]],Counter())[y!=e["start"]]+=1
    outputs=[]
    for e in events:
        count=votes.get(group[e["cue"]],Counter())
        move=count[True]-count[False]
        outputs.append(None if not move else 3-e["start"] if move>0 else e["start"])
    return outputs


def birth(seed,live,restart):
    manifest,card=layout(seed)
    board=dna.grow(card)
    links=dna.audit(card,board)
    assert all(links[m["cue"]]==m["site"] for m in manifest)
    newborn=live("grow",board)
    # Only now assign a convention. No labels return to development.
    fixed=sorted({m["parent"] for m in manifest})
    moving=sorted(random.Random(2000+seed).sample(fixed,2))
    other=sorted(set(fixed)-set(moving))
    trained=[m for m in manifest if not m["exam"]]
    held=[m for m in manifest if m["exam"]]
    a,b,c=[next(m["cue"] for m in held if m["parent"]==p)
           for p in (moving[0],other[0],moving[1])]
    test=[scene(m["cue"],s) for m in trained+held for s in (0,3)]
    order=random.Random(3000+seed).sample(range(32),32)
    lookup={m["cue"]:m["parent"] for m in manifest}
    shuffle=random.Random(1000+seed)
    arms=dict(intact=links,freeze=links,exchange=exchange(links,a,b),sham=exchange(links,a,c))
    for j in range(10):
        arms[f"shuffle{j}"]=shuffle.sample(links,24)
    measure=dict(seed=seed,manifest=manifest,card=card,mesh=sha(board),birth=newborn,
                 birth_hash=sha([board,newborn]),moving_A=moving,swap=[a,b],sham=[a,c],
                 schedule=order,exam=test,worlds={},
                 bytes={k:len(dump(v).encode()) for k,v in
                        dict(graph=links,genome=card,board=board,plastic=newborn).items()})
    for twin in ("A","B"):
        truth=[3-e["start"] if ((lookup[e["cue"]] in moving)==(twin=="A")) else e["start"]
               for e in test]
        lessons=[(test[i],truth[i]) for i in order]
        live("grow",board)
        at_birth=live("exam",test)
        world=dict(truth=truth,birth=at_birth,glossary=reference(lessons,test,range(24)),
                   graph=reference(lessons,test,links),arms={})
        for name,targets in arms.items():
            gene=dna.write(targets)
            grown=board if targets is links else dna.grow(gene)
            assert dna.audit(gene,grown)==targets and Counter(targets)==Counter(links)
            assert live("grow",grown)==newborn
            live("restore",newborn)
            first=teach(live,lessons[:16],name=="freeze")
            middle=live("state")
            last=teach(live,lessons[16:],name=="freeze")
            final=live("state")
            answers=live("exam",test)
            row=dict(contacts=targets,train=first+last,exam=answers,
                     **summarize(test,answers,truth))
            world["arms"][name]=row
            if name!="intact":
                continue
            world.update(mid=middle,learned=final,learned_hash=sha(final))
            assert middle!=final and newborn!=middle
            restart("grow",grown)
            restart("restore",middle)
            assert teach(restart,lessons[16:])==last and restart("state")==final
            assert restart("exam",test)==answers
            restart("restore",final)
            assert restart("exam",test)==answers
            world["restart"]=True
            swaps={a:b,b:a}
            world["controls"]={}
            for arm,ev,options in [
                ("swap_cue",[dict(e,cue=swaps.get(e["cue"],e["cue"])) for e in test],{}),
                ("no_cue",[dict(e,cue=None) for e in test],{}),
                ("early",test,dict(clock=3)),("late",test,dict(clock=5)),
                ("seam",test,dict(cut=True)),("motor",test,dict(blind=True)),
                ("long_arc",[dict(e,direction=-e["direction"]) for e in test],{}),
            ]:
                outs=live("exam",ev,options)
                world["controls"][arm]=dict(exam=outs,**summarize(ev,outs,truth))
            # Remove one entire direction of experience, preserving count.
            live("restore",newborn)
            teach(live,[item for item in lessons if item[0]["start"]==0]*2)
            outs=live("exam",test)
            world["controls"]["one_way"]=dict(exam=outs,**summarize(test,outs,truth))
            live("restore",final)
            trace=[]
            for targets2 in [links,arms["exchange"]]:
                live("grow",dna.grow(dna.write(targets2)))
                live("restore",final)
                for cue in [a,b]:
                    trace.append(dict(cue=cue,site=targets2[cue],
                                      springs=live("exam",[scene(cue,0)],dict(detail=True))[0]))
            world["trace"]=trace
        measure["worlds"][twin]=world
    return measure


def report(result):
    summary=[]
    for twin,w in result["worlds"].items():
        arms=w["arms"]
        main=arms["intact"]
        picked=main["picks"]
        changes={name:[result["exam"][i]["cue"] for i,(p,q) in enumerate(zip(picked,ps)) if p!=q]
                 for name,ps in [("links",arms["exchange"]["picks"]),
                                 ("cue",w["controls"]["swap_cue"]["picks"]),
                                 ("sham",arms["sham"]["picks"])]}
        pair=sorted(result["swap"]*2)
        shuffle=[sum(row["members"][16:]) for key,row in arms.items() if key.startswith("shuffle")]
        row=dict(seed=result["seed"],twin=twin,trained=sum(main["members"][:16]),
                 new=sum(main["members"][16:]),shuffles=shuffle,
                 advantage=(sum(main["members"][16:])-sum(shuffle)/10)/8,
                 exchange=sorted(changes["links"])==pair and sorted(changes["cue"])==pair
                 and not changes["sham"] and all(
                    arms["exchange"]["picks"][i]==3-w["truth"][i]
                    for i,e in enumerate(result["exam"]) if e["cue"] in pair),
                 changes=changes,freeze=arms["freeze"]["right"],
                 controls={k:[v["right"],v["tied"]] for k,v in w["controls"].items()},
                 graph=sum(x==y for x,y in zip(w["graph"][32:],w["truth"][32:])),
                 glossary=sum(x==y for x,y in zip(w["glossary"][32:],w["truth"][32:])))
        summary.append(row)
    ma,mb=[w["arms"]["intact"]["members"][16:] for w in result["worlds"].values()]
    return dict(both=sum(a and b for a,b in zip(ma,mb)),worlds=summary)


def run(folder):
    import gzip
    folder.mkdir(parents=True,exist_ok=False)
    interface()
    summaries=[]
    with Live() as live, Live() as restart:
        start=time.perf_counter()
        for seed in [11,29,47]:
            data=birth(seed,live,restart)
            entry=report(data)
            entry["digest"]=sha(data)
            summaries.append(entry)
            print(dump(entry),flush=True)
            (folder/f"{seed}.json.gz").write_bytes(gzip.compress(dump(data).encode(),mtime=0))
        elapsed=time.perf_counter()-start
        bills=[live("bill"),restart("bill")]
    rows=[row for s in summaries for row in s["worlds"]]
    advantage=sum(row["advantage"] for row in rows)/len(rows)
    passed=all(row["trained"]>=14 and row["new"]>=7 and row["exchange"] for row in rows)
    passed=passed and advantage>=.2 and all(s["both"]>=6 for s in summaries)
    summary=dict(births=summaries,pooled=advantage,gate=passed)
    (folder/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    (folder/"timing.json").write_text(json.dumps(dict(processes=bills,wall=elapsed,
        ms_per_event=1000*elapsed/sum(b["steps"] for b in bills)),indent=2)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,help="Fresh folder. Omit for a full replay and digest comparison.")
    args=p.parse_args()
    if args.out:
        run(args.out)
    else:
        import tempfile
        import gzip
        source=ROOT/"genesis/results"
        with tempfile.TemporaryDirectory() as tmp:
            replay=Path(tmp)/"repeat"
            run(replay)
            old=json.loads((source/"summary.json").read_bytes())
            assert old==json.loads((replay/"summary.json").read_bytes())
            for row in old["births"]:
                seed=row["worlds"][0]["seed"]
                for folder in (source,replay):
                    data=json.loads(gzip.decompress((folder/f"{seed}.json.gz").read_bytes()))
                    assert sha(data)==row["digest"]
            print("All three births, six worlds, interventions and checkpoints reproduced.")
