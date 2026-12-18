"""Cross the timing intervention with the feedback intervention."""
import json
from pathlib import Path
from .seam_school import session, batch, partition, cases, score, dna, sizes


def paired(rows,flip=False):
    return [dict(e,delay=i%2) for i,e in enumerate(batch(rows,True,flip))]


def fork(seed):
    gene=dna.write(seed,True)
    train,test=partition(seed)
    held=[dict(e,delay=i) for i in (0,1) for e in batch(test)]
    first=session(gene,paired(train))
    clean=paired(train[:24])
    forked={}
    for name,other in (("loss",paired(train[:24],True)),("matched",clean)):
        middle=session(gene,clean+other,first["saved"])
        again=session(gene,paired(train),middle["saved"])
        for label,out in (("first",first),("middle",middle),("again",again)):
            s=out["saved"]
            actual=session(gene,held,s)["results"]
            forked[name+"-"+label]=dict(score(test*2,actual),links=sizes(s))
        if name=="loss":
            state=again["saved"]
    forked["cut"]=score(test*2,session(gene,held,state,cut=True)["results"])
    deeper=cases(3)
    forked["deep"]=score(deeper,session(gene,batch(deeper),state)["results"])
    init=dict(held[0],count=0)
    snapshot=session(gene,[init],state)["saved"]
    for delay in (0,1,2):
        cold=session(gene,[dict(reset=False,count=2,observations=[],delay=delay)],snapshot)
        direct=session(gene,[dict(held[0],delay=delay)],state)
        assert cold==direct
    return forked,snapshot


if __name__=="__main__":
    import sys
    path=Path(sys.argv[1])
    path.mkdir(parents=True)
    for seed in (11,29,47):
        report,saved=fork(seed)
        for k,r in (("trial",report),("wave",saved)):
            (path/f"{k}-{seed}.json").write_text(json.dumps(r,separators=(",",":"))+"\n")
        print(seed,report["loss-again"],flush=True)
