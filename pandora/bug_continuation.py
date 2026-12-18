"""A new practice block for the one pupil with held recall errors."""
import json
import random
from .bug_consequence import LAB, history, targets, worker, grade, learn, practice, challenges


def challenge(seed=4911,n=19):
    rng=random.Random(seed)
    rows=[]
    while len(rows)<48:
        stream,_=history(rng,n)
        a,b=targets(stream,"KM",True)
        if None not in a+b and a[2]!=b[2]:
            rows.append(stream)
    return rows


def run():
    old=json.loads((LAB/"11-reverse.json").read_bytes())
    with worker(old) as c:
        before=grade(c,challenge(),True)
        rewards=learn(c,practice(4911,2048),True)
        state=c(save=True)
    with worker(state) as c:
        after=grade(c,challenge(),True)
        original=grade(c,challenges(11),True)
    result=dict(before=before,after=after,original=original,rewards=sum(rewards))
    for name,value in (("continuation",result),("11-continued",state)):
        with (LAB/f"{name}.json").open("x") as f:
            json.dump(value,f,indent=2)
    print(result)


def contrast():
    old=json.loads((LAB/"11-reverse.json").read_bytes())
    normal=json.loads((LAB/"11-continued.json").read_bytes())
    rows=list(practice(4911,2048))
    for i in range(0,len(rows),2):
        stream,_=rows[i]
        stream[2:]=[stream[1]]*(len(stream)-2)
    with worker(old) as c:
        rewards=learn(c,rows,True)
        steady=c(save=True)
    results={"rewards":sum(rewards)}
    for arm,state in [("before",old),("ordinary",normal),("repeated",steady)]:
        with worker(state) as c:
            results[arm]=[grade(c,t,True)["correct"] for t in
                          (challenges(11),challenge(),challenge(4912,23))]
    for name,value in (("contrast",results),("11-repeated",steady)):
        with (LAB/f"{name}.json").open("x") as f:
            json.dump(value,f,indent=2)
    print(results)


def budget():
    from .bug_consequence import dna
    old=json.loads((LAB/"11-reverse.json").read_bytes())
    normal=json.loads((LAB/"11-continued.json").read_bytes())
    with worker(dict(old,gene=dna.seebug(11,bounded=True))) as c:
        rewards=learn(c,practice(4911,2048),True)
        fresh=c(save=True)
    results={"rewards":sum(rewards)}
    for arm,state in [("before",old),("ordinary",normal),("bounded",fresh)]:
        with worker(state) as c:
            results[arm]=[grade(c,t,True)["correct"] for t in
                          (challenges(11),challenge(),challenge(4912,23),challenge(4913,27))]
    for name,value in (("budget",results),("11-budget",fresh)):
        with (LAB/f"{name}.json").open("x") as f:
            json.dump(value,f,indent=2)
    print(results)

def temporary():
    from .bug_consequence import dna, world, measure
    old=json.loads((LAB/"11-reverse.json").read_bytes())
    normal=json.loads((LAB/"11-continued.json").read_bytes())
    rows=list(practice(4911,2048))
    count=next(i+1 for i,(_,cue) in enumerate(rows) if cue!=rows[0][1])
    with worker(dict(old,gene=dna.seebug(11,bounded=True))) as c:
        bits=learn(c,rows[:count],True)
        partial=c(save=True)
    with worker(dict(partial,gene=dna.seebug(11))) as c:
        bits+=learn(c,rows[count:],True)
        fresh=c(save=True)
    results={"rewards":sum(bits),"contracted_trials":count}
    for arm,state in [("before",old),("ordinary",normal),("temporary",fresh)]:
        with worker(state) as c:
            results[arm]=[grade(c,t,True)["correct"] for t in
                          (challenges(11),challenge(),challenge(4912,23),challenge(4913,27),challenge(4914,33))]
    for tag in ["budget","temporary"]:
        pupil=fresh if tag=="temporary" else json.loads((LAB/"11-budget.json").read_bytes())
        with worker(pupil) as c:
            hits=[]
            for n in (8,12):
                scene=world(11,n)
                base=c(arena=dict(scene,arm="original",cue=None))["trace"]
                for cue in "KM":
                    trace=c(arena=dict(scene,cue=cue))["trace"]
                    hits.append(measure(trace,base,scene,targets(scene["stream"],cue,True)[0])["hit"])
            results[tag+"_live"]=hits
    for name,value in (("temporary",results),("11-temporary",fresh)):
        with (LAB/f"{name}.json").open("x") as f:
            json.dump(value,f,indent=2)
    print(results)


if __name__=="__main__":
    run()
    contrast()
    budget()
    temporary()
