"""Run python -m pandora.dream_arrivals OUT after causal_dream."""
from itertools import permutations
import random
from pathlib import Path
import sys
from .causal_dream import trees, questions, SEEDS, mendel, offline, save, totals


def varied():
    rng=random.Random(851)
    for w in trees():
        sites=[i for i,p in enumerate(w["parents"]) if p>=0]
        for j in rng.sample(sites,rng.choice([1,2])):
            w["lags"][j]=2
        yield w


def rhythms():
    for a,b in permutations(range(4),2):
        seq=[]
        for t in range(13):
            row=[None]*4
            row[a]=int(t%3==0)
            row[b]=int(t%5<2)
            seq.append(row)
        yield dict(background=0,steps=12,clamps=seq[0],program=seq)


def study(out,seed,worlds,qs,programs):
    stats={}
    rng=random.Random(seed+823)
    bg=[rng.randrange(2) for _ in range(8)]
    def test(name,gene,records,queries,cut=None):
        board=mendel.grow(gene)
        jobs=[dict(saved=r["saved"],questions=queries,cut=cut or {}) for r in records]
        pred=offline(board,jobs,True)
        stats[name]=totals(pred,worlds,queries)
        print(seed,name,stats[name]["exact"],stats[name]["hits"],flush=True)
        return pred
    for layers in (1,2):
        gene=mendel.write(seed,layers)
        board=mendel.grow(gene)
        passive,=offline(board,[dict(world=worlds[0],mode="passive",backgrounds=bg[:4])])
        def learn(old,rest):
            return offline(board,[dict(world=w,mode="active",backgrounds=rest,saved=r["saved"])
                                  for w,r in zip(worlds,old,strict=True)])
        one=learn([passive]*len(worlds),bg[:4])
        two=learn(one,bg[4:])
        if layers==1:
            test("earlyOnly",gene,two,qs)
            continue
        test("onePass",gene,one,qs)
        data=save(out/f"lag-{seed}-contacts.json",dict(gene=gene,passive=passive,one=one,two=two))
        final=test("twoPass",gene,data["two"],qs)
        assert final==test("restart",data["gene"],data["two"],qs)
        save(out/f"lag-{seed}-predictions.json",final)
        rhythmic=test("overlap",gene,data["two"],programs)
        save(out/f"lag-{seed}-overlap.json",rhythmic)
        test("motorCut",gene,data["two"],programs,dict(motor=True))
    return stats


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    worlds=list(varied())
    qs=questions(6)
    programs=list(rhythms())
    save(out/"lag-worlds.json",dict(worlds=worlds,questions=qs,programs=programs))
    save(out/"lag-scores.json",{s:study(out,s,worlds,qs,programs) for s in SEEDS})
