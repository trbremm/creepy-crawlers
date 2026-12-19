"""Rehearse stroke budgets with a second, local retina."""
import json
from .sketch import HOME, SEEDS, pictures, sketch, reader, run, save, escher
from .sketch_space import AUDIT


def shape(points):
    p=[0]*432
    for x,y in points:
        p[x+24*y]=.8
    return p


def rectangles():
    return [shape((x,y) for x in range(a,b+1) for y in range(c,d+1)
                  if x in (a,b) or y in (c,d))
            for a,b in [(1,10),(4,17),(2,20),(9,21)]
            for c,d in [(2,9),(3,15),(6,16)]]


def diamonds():
    for r in range(4,9):
        dots={(x,y) for x in range(24) for y in range(18)
              if abs(x-11)+abs(y-9)==r}
        yield shape(dots)
        # Move the two tips one step out, preserving ink mass.
        yield shape((x+(1 if x>11 else -1),y) if y==9 else (x,y) for x,y in dots)


def pupil(seed,wide=False):
    organ=escher.grow(escher.retina(seed))
    state=run(organ,[dict(lesson=rectangles(),wide=wide)],outline=True)[0]
    return dict(organ=organ,state=state)


def largest(p):
    unseen={i for i,v in enumerate(p) if v}
    sizes=[]
    while unseen:
        stack=[unseen.pop()]
        n=0
        while stack:
            i=stack.pop()
            n+=1
            for j in list(unseen):
                if abs(j%24-i%24)<=1 and abs(j//24-i//24)<=1:
                    stack.append(j)
                    unseen.remove(j)
        sizes.append(n)
    return max(sizes,default=0),sum(sizes)


def main(wide=False,tips=False):
    def pupils(seeds):
        return dict(eyes=list(map(reader,seeds)),fine=[pupil(s,wide) for s in seeds],wide=wide)
    team=pupils(SEEDS)
    fresh=pupils(AUDIT)
    name=wide if isinstance(wide,str) else "tips" if tips else "join" if wide else "outline"
    for seed in SEEDS:
        gene=getattr(sketch,"outline" if name in ("waves","late","piece") else name)(seed)
        board=sketch.grow(gene)
        goal=pictures()[1]
        old=json.loads((HOME/f"space-{seed}.json").read_bytes())["test"]["exam"]["live"]["paper"]
        school=run(board,[dict(team,goal=goal,practice=True)],outline=True)[0]
        print(seed,[(next((n for n,(a,b) in enumerate(t["rows"]) if a and b),None))
                    for t in school["trials"]],flush=True)
        job=dict(fresh,goal=goal,saved=school["state"],probes=[old,*diamonds()])
        test=run(board,[job],outline=True)[0]
        assert run(sketch.grow(gene),[job],outline=True)==[test]
        print(test["limit"],test["k"],test["live"],"old/new",largest(old),largest(test["paper"]),
              "scatter",sum(v==1 for p in test["shuffles"] for v in p["close"]),
              "probes",[p["close"][0] for p in test["probes"]],flush=True)
        save(HOME/f"{name}-{seed}.json",dict(gene=gene,school=school,test=test,
             fine=[p["state"] for p in fresh["fine"]]))


if __name__=="__main__":
    import sys
    modes={"--late":"late","--waves":"waves","--piece":"piece","--join":True,"--tips":True}
    main(modes[sys.argv[1]] if len(sys.argv)>1 else False,"--tips" in sys.argv)
