"""One mixed-length school for both Turing's strain mesh and the switch."""
import json
from pathlib import Path
import random

from .seam_school import session, batch, partition, cases, score, dna, sizes


def split(seed):
    a,b=partition(seed)
    rows=cases(3)
    random.Random(seed+9000).shuffle(rows)
    return a+rows[128:], (b,rows[:128])


def packets(rows,gene,teach=False,delays=(0,1),hold=False):
    result=[]
    for e in batch(rows,teach):
        if gene['mixed']['projection']!='legacy':
            first,*rest=e['observations']
            e=dict(e,observations=[2*first,*rest])
        for delay in delays:
            result.append(dict(e,delay=delay,hold=hold))
    return result


def pupil(seed,receptor,projection,mode='dense'):
    train,_=split(seed)
    gene=dna.mixed(seed,receptor,projection)
    examples=packets(train,gene,True)
    result=session(gene,examples,mode=mode)
    assert len(result["changes"])==1
    return result["saved"]


def exam(state,groups,delays=(0,1),hold=False,cut=False):
    gene=state["gene"]
    stimuli=[p for rows in groups for p in packets(rows,gene,delays=delays,hold=hold)]
    out=session(gene,stimuli,state,cut=cut)["results"]
    scores=[]
    i=0
    for rows in groups:
        n=len(rows)*len(delays)
        scores.append(score([r for r in rows for _ in delays],out[i:i+n]))
        i+=n
    return scores


def screen(seed):
    _,groups=split(seed)
    report={}
    for receptor in ("switch","strain"):
        for projection in ("legacy","same","bits"):
            state=pupil(seed,receptor,projection)
            r=exam(state,groups)
            report[receptor+"-"+projection]=r
            print(seed,receptor,projection,[v["whole"] for v in r],flush=True)
    return report


def compare(seed):
    _,groups=split(seed)
    report={}
    for receptor in ("switch","strain","second","hybrid","passive"):
        for projection in (("spread",) if receptor in ("switch","strain") else ("bits","spread")):
            state=pupil(seed,receptor,projection)
            r=exam(state,groups)
            report[receptor+"-"+projection]=r
            print(seed,receptor,projection,[v["whole"] for v in r],flush=True)
    return report


def thresholds(seed):
    _,groups=split(seed)
    report={}
    for receptor in ("quiet","deaf","quiet_hybrid","deaf_hybrid"):
        state=pupil(seed,receptor,"spread")
        r=exam(state,groups)
        report[receptor]=r
        print(seed,receptor,[v["whole"] for v in r],flush=True)
    return report


if __name__=="__main__":
    import sys
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True)
    for seed in (11,29,47):
        (folder/f"screen-{seed}.json").write_text(json.dumps(screen(seed),indent=2)+"\n")
        (folder/f"compare-{seed}.json").write_text(json.dumps(compare(seed),indent=2)+"\n")
        (folder/f"threshold-{seed}.json").write_text(json.dumps(thresholds(seed),indent=2)+"\n")
