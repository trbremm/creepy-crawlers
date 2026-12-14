"""Read the saved routing and fixed-prompt graft replay. Standard Python."""
from pathlib import Path
import json
import sys
from statistics import mean

data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else
                       Path(__file__).with_name("listen_port.json")).read_text())


def pick(row):
    return row.index(max(row))


def report(d):
    worlds = d["worlds"]
    print(*d["names"],"good",d["good"],"edits",len(d["cases"]))
    print("gate routes/48 both-orders/12 | target retained joint open-wins-kept | mean abs other drift")
    for name in [*d["attention"],"open","closed","oracle"]:
        route = "-"
        if name in d["attention"]:
            ok = [pick(row)==n%2 for n,row in enumerate(d["attention"][name])]
            groups = []
            for i,(order,p) in enumerate(worlds):
                if order==0:
                    j = worlds.index([1,p[::-1]])
                    groups.append(all(ok[2*i:2*i+2]+ok[2*j:2*j+2]))
            route = f"{sum(ok)} {sum(groups)}"
        if not d["cases"]:
            print(name,route)
            continue
        rows = []
        for n,(i,j,s) in enumerate(d["cases"]):
            o = 1-s
            a,b = worlds[i][1],worlds[j][1]
            y = d["outputs"][name][n]
            x = d["outputs"]["closed"][n]
            t = pick(y[s])==b[s]
            keep = pick(y[o])==a[o]
            drift = abs((y[o][b[s]]-y[o][a[s]])-(x[o][b[s]]-x[o][a[s]]))
            rows.append((t,keep,t and keep,t and pick(d["outputs"]["open"][n][s])==b[s],drift))
            if len(sys.argv)>2 and name in ("open","11","swap11","oracle") and i==int(sys.argv[2]):
                print(" ",name,i,j,a,"->",b,"got",list(map(pick,y)),round(drift,4))
        *counts,drifts = zip(*rows)
        print(name,route,"|",*map(sum,counts),"|",round(mean(drifts),5))


print(data["seconds"],data["colours"])
for d in data["tests"]:
    report(d)
