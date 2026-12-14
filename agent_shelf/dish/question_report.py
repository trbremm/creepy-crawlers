"""Read the paired edit trace with standard Python."""
from pathlib import Path
import json
import sys
from statistics import mean

data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else
                       Path(__file__).with_name("question_replay.json")).read_text())
cases = data["cases"]
old, new = data["original"], data["edited"]
pairs = [(k,cases.index([j,i,s])) for k,(i,j,s) in enumerate(cases) if i<j]
choices = [(k,l) for k,(i,j,s) in enumerate(cases) for l,(a,b,t) in enumerate(cases)
           if i==a and s==t and j<b]


def pick(row):
    return [x.index(max(x)) for x in row]


def effect(g,h,k,q):
    s = cases[k][2]
    a,b = new[k][s], old[k][s]
    return (g[k][q][a]-g[k][q][b])-(h[k][q][a]-h[k][q][b])


def both(flags):
    return sum(flags[k] and flags[l] for k,l in pairs)


print("Seconds",data.get("loop_seconds"),data.get("seconds"))
print("source route | wins gained lost other_wrong host_ok stable_wins stable_pairs collisions | mean target other")
for d,r in data["results"].items():
    first = [pick(row)==t for row,t in zip(r.get("graft",r.get("graft_to18")),new)]
    for suffix in ("","_loop","_to18"):
        if "graft"+suffix not in r:
            continue
        g,h = r["graft"+suffix],r["host"+suffix]
        y = list(map(pick,g))
        win = [a==b for a,b in zip(y,new)]
        ok = [pick(a)==b for a,b in zip(h,old)]
        stable = [a and b for a,b in zip(win,ok)]
        shifts = [[effect(g,h,k,q) for q in (s,1-s)] for k,(_,_,s) in enumerate(cases)]
        print(d,suffix or "once","|",sum(win),sum(a and not b for a,b in zip(win,first)),
              sum(b and not a for a,b in zip(win,first)),
              sum(y[k][1-s]!=old[k][1-s] for k,(_,_,s) in enumerate(cases)),
              sum(ok),sum(stable),both(stable),str(sum(y[k]==y[l] for k,l in choices))+"/"+str(len(choices)),
              "|",*(round(mean(x),3) for x in zip(*shifts)))
        if not suffix:
            baseline = shifts
        if suffix=="_loop":
            delta = [(a-c,b-e) for (a,b),(c,e) in zip(shifts,baseline)]
            print("  selective margin gains in both directions",both([a>max(0,b) for a,b in delta]))
            for k,l in pairs:
                print(" ",cases[k][:2],*(tuple(round(x,3) for x in delta[j]) for j in (k,l)))
        if len(sys.argv)>2:
            for k,(i,j,s) in enumerate(cases):
                if i==int(sys.argv[2]):
                    print(" ",i,j,"goal",new[k],"got",y[k],"control",pick(h[k]))
