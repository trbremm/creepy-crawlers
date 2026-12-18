"""Protocol adapter and external examiner for paid return links."""
from pathlib import Path
import copy
import json
import random
import subprocess
from mendel import return_seams as dna
from .seam_cases import cases, partition

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT/"ouroboros/seam-school"
FILES = ["pandora/seam_school.mjs","volumes/return_seams.mjs","volumes/voice.mjs"]


def session(gene,episodes,saved=None,**opts):
    board = dna.grow(gene)
    if saved is not None:
        if dna.grow(saved["gene"])["gene"] != board["gene"]:
            raise ValueError("wrong checkpoint genome")
        saved=dict(saved,gene=board["gene"])
    cmd = ["node","--permission",*["--allow-fs-read="+p for p in FILES],FILES[0]]
    packet = dict(board=board,episodes=episodes,saved=saved,**opts)
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,
        input=json.dumps(packet,allow_nan=False).encode(),timeout=180))


def batch(rows, teach=False, flip=False):
    episodes = []
    for row in rows:
        obs = row["observations"]
        episode = dict(reset=True,observations=obs,count=len(obs)-1)
        if teach:
            episode["labels"] = [[a,b,c^int(flip)] for a,b,c in row["answers"]]
        episodes.append(episode)
    return episodes


def score(rows, replies):
    pairs = events = joint = unchanged = hits = 0
    by_return = [0]*len(rows[0]["answers"])
    for row,actual in zip(rows,replies,strict=True):
        match = []
        for i,(wanted,got) in enumerate(zip(row["answers"],actual,strict=True)):
            pair, event = wanted[:2]==got[:2], wanted[2]==got[2]
            pairs += pair
            events += event
            match.append(pair and event)
            by_return[i] += pair and event
            if row["edits"][-1-i]%2==wanted[wanted[2]]:
                unchanged += 1
                hits += event
        joint += all(match)
    return dict(trials=len(rows),whole=joint,returns=len(rows)*len(by_return),
                pairs=pairs,events=events,unchanged=unchanged,unchanged_hits=hits,
                by_return=by_return)


def train(gene,rows,saved=None,mode="live",price=1,flip=False):
    out=session(gene,batch(rows,True,flip),saved,mode=mode,price=price)
    return out["saved"],out["change"]


def sizes(saved):
    return [len(row) for row in saved["links"]]


def disrupt(saved,seed):
    other = copy.deepcopy(saved)
    order = list(range(162))
    random.Random(seed+1000).shuffle(order)
    for row in other["links"]:
        for e in row:
            e["source"] = order[e["source"]]
    return other


def study(seed):
    gene=dna.write(seed)
    train_rows, exam=partition(seed)
    lessons=batch(train_rows,True)
    # Feedback is the only difference between the two middle blocks.
    matched=batch(train_rows[:24],True)*2
    ambiguous=batch(train_rows[:24],True)+batch(train_rows[:24],True,True)
    phases = {}
    snapshots = {}
    for name,middle in (("loss",ambiguous),("matched",matched)):
        state=None
        for period,block in (("first",lessons),("middle",middle),("again",lessons)):
            result=session(gene,block,state)
            assert len(result["changes"])==1
            state=result["saved"]
            k=name+"-"+period
            phases[k]=result["change"]
            snapshots[k]=state
    live=snapshots["loss-first"]
    assert live==snapshots["matched-first"]
    expensive, phases["expensive"]=train(gene,train_rows,live,price=100)
    retain, phases["retain"]=train(gene,train_rows,live,mode="retain",price=100)
    restored, phases["cheap"]=train(gene,train_rows,expensive)
    flipped,_=train(gene,train_rows,flip=True)
    shuffled=disrupt(live,seed)
    refit,_=train(gene,train_rows,shuffled,mode="fixed")
    snapshots.update(expensive=expensive,retain=retain,cheap=restored,
                     blocked=train(gene,train_rows,mode="fixed")[0],
                     dense=train(gene,train_rows,mode="dense")[0],
                     shuffled=shuffled,refit=refit,flipped=flipped)
    def assess(state,rows,**kwargs):
        replies=session(gene,batch(rows),state,**kwargs)["results"]
        return dict(score(rows,replies),links=sizes(state)),replies
    metrics={}
    for name,state in snapshots.items():
        metrics[name],_=assess(state,exam)
    metrics["cut"],_=assess(live,exam,cut=True)
    metrics["deep"],_=assess(live,cases(3))
    # Stronger than dropping a partially informative bit in the exam alone.
    blind=copy.deepcopy(train_rows+exam)
    for row in blind:
        row["observations"][1:]=[v&~1 for v in row["observations"][1:]]
    limited,_=train(gene,blind[:48])
    metrics["no_target"],_=assess(limited,blind[48:])
    _,warm=assess(live,exam)
    _,opposite=assess(flipped,exam)
    same_sources=all({e["source"] for e in x}=={e["source"] for e in y}
                     for x,y in zip(live["links"],flipped["links"]))
    reversals=sum(x[2]!=y[2] for a,b in zip(warm,opposite) for x,y in zip(a,b))
    # Stop immediately after sensation. A second cold process sees only
    # a validated genome, wave checkpoint, learned links and return pulses.
    i=0
    before=session(gene,[dict(batch(exam)[i],count=0)],live)["saved"]
    cold=session(gene,[dict(reset=False,observations=[],count=2)],before)["results"][0]
    assert cold==warm[i]
    blank=session(gene,[dict(reset=True,observations=[],count=2)],before)["results"][0]
    assert blank==[[None]*3]*2
    return dict(seed=seed,metrics=metrics,phases=phases,same_sources=same_sources,
                event_reversals=reversals,held=[r["observations"] for r in exam],
                replies=warm,first_cold=cold,cleared=blank), before


def run(folder):
    folder.mkdir(parents=True)
    for seed in (11,29,47):
        report,state=study(seed)
        for name,data in ((str(seed),report),(f"state-{seed}",state)):
            (folder/f"{name}.json").write_text(json.dumps(data,separators=(",",":"))+"\n")
        print(seed,report["metrics"]["loss-first"],flush=True)


if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]))
