"""Paired sixth-trial experiment using the explorers' frozen sensory relationships."""
from pathlib import Path
import json
import numpy as np
from mendel import crossing as dna
from mendel.guilds import choose, EVEN
from volumes.crossing import fields, proposals
from .plastic_search import HOME,read

GOAL="Test it"


def school(task,cards,bank):
    motion=task=="motion"
    x=bank["fresh" if motion else "memory"]
    y=x if motion else bank["changed"]
    graphs=read("neighbours/"+task+"-graphs.json")
    panels=read("neighbours/"+task+"-search.json")
    result={"outside":[],"unseen":[]}
    for line,card in enumerate(cards):
        board=dna.grow(card)
        shape=board["shape"]
        for fold,design in enumerate(x):
            idx=line if motion else line*len(x)+fold
            trace=graphs[idx]
            links=np.array(trace["graph"]["edges"],bool)
            known=np.diag(trace["graph"]["count"])>0
            scrambled=np.zeros_like(links)
            for i,j in trace["maps"]["permuted"]:
                scrambled[i,j]=True
            signals,permuted=fields(links,shape),fields(scrambled,shape)
            held=np.delete(y,fold,axis=0)[...,:2].mean(axis=(0,3)).ravel()*30
            feedback=design.reshape(len(links),3)
            for draw in range(16):
                old=panels[line][fold*16+draw]["learned"]
                path=[i*shape[1]+j for i,j in old["path"]]
                prefix=path[:5]
                grades={p:float(feedback[p,:2].mean()) for p in prefix}
                order=np.random.default_rng(413000+10000*line+100*fold+draw).permutation(len(links))
                for mode in result:
                    row=proposals(prefix,grades,links,known,signals,permuted,order,mode=="unseen")
                    row.update(line=line,fold=fold,draw=draw,prefix=prefix)
                    picks=row.pop("picks")
                    picks["original"]=path[5]
                    row["arms"]={}
                    for arm,p in picks.items():
                        choices=prefix+[p]
                        assert len(set(choices))==6
                        best=choices[choose(EVEN,[feedback[k] for k in choices])]
                        if arm=="original":
                            assert abs(held[best]-old["loss"])<1e-10
                        if arm=="cross" and row["active"]:
                            assert not links[row["a"],p] and not links[row["b"],p]
                            assert mode!="unseen" or not known[p]
                        row["arms"][arm]=dict(p=p,new=not bool(known[p]),winner=best,
                            chosen=best==p,loss=float(held[best]),candidate=float(held[p]),
                            potential=float(min(held[k] for k in choices)))
                    result[mode].append(row)
    return result


def summarize(rows):
    active=[r for r in rows if r["active"]]
    arms={}
    for name in rows[0]["arms"]:
        tests=[r["arms"][name] for r in rows]
        diff=[r["arms"]["cross"]["loss"]-t["loss"] for r,t in zip(rows,tests)]
        arms[name]=dict(**{k:float(np.mean([t[k] for t in tests])) for k in ("loss","potential","candidate")},
            chosen=sum(t["chosen"] for t in tests),changed=sum(t["p"]!=r["arms"]["cross"]["p"] for t,r in zip(tests,rows)),
            wins=sum(d< -1e-10 for d in diff),losses=sum(d>1e-10 for d in diff),
            active_loss=float(np.mean([r["arms"][name]["loss"] for r in active])) if active else None,
            lines=[float(np.mean([t["loss"] for t,r in zip(tests,rows) if r["line"]==j])) for j in range(8)])
    return dict(count=len(rows),sources=sum(r["b"] is not None for r in rows),
                eligible=sum(r["eligible"]>0 for r in rows),active=len(active),
                unseen=sum(r["arms"]["cross"]["new"] for r in active),
                selected=sum(r["arms"]["cross"]["chosen"] for r in active),
                distinct=len({r["arms"]["cross"]["p"] for r in active}),arms=arms)


def run(folder,verify=False):
    def save(name,data):
        path=folder/(name+".json")
        payload=json.dumps(data,allow_nan=False,indent=None if name.endswith("trials") else 2)
        if verify:
            if json.loads(payload)!=json.loads(path.read_bytes()):
                raise ValueError(path)
        else:
            path.write_text(payload)
    save("request",dict(request=GOAL,operation="pandora/crossing.py",task="cross two neighbourhoods",
                        judge=EVEN,budget=6))
    cards={task:[dna.write(c) for c in children] for task,children in read("neighbours/genome.json").items()}
    save("genome",cards)
    stats={}
    with np.load(HOME/"neighbour-responses.npz") as bank:
        for task in cards:
            rows=school(task,cards[task],bank)
            stats[task]={mode:summarize(trials) for mode,trials in rows.items()}
            save(task+"-trials",rows)
    save("results",stats)
    return dict(replayed=verify,active={k:[r["active"] for r in v.values()] for k,v in stats.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
