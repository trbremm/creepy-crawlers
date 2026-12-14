"""Standard Python. Counts complete two-question, two-order groups."""
from collections import defaultdict
from statistics import mean
import json
import sys
from pathlib import Path

def pick(z):
    return z.index(max(z))

def report(rows):
    for near in sorted({r.get("near",False) for r in rows}):
        for kind in dict.fromkeys(r["kind"] for r in rows):
            panel = [r for r in rows if r.get("near",False)==near and r["kind"]==kind and max(r.get("p",[0]))<=1]
            print("near" if near else "far",kind,len(panel),end=" ")
            for name in panel[0]["scores"]:
                groups = defaultdict(list)
                for r in panel:
                    p = r["colours"] if "colours" in r else (r["p"][::-1] if r["order"] else r["p"])
                    groups[tuple(p),r["pair"]].append(pick(r["scores"][name])==r["s"])
                assert all(len(g)==4 for g in groups.values())
                print(f"{sum(map(sum,groups.values()))}/{sum(map(all,groups.values()))}",end=" ")
            print()
if __name__=="__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    if "records" not in data:
        rows = data if isinstance(data,list) else data["rows"]
        print("correct/complete groups",*rows[0]["scores"])
        report(rows)

def edits(data):
    rows = data["rows"]
    sums = defaultdict(list)
    for t in data["tail"]:
        good = t["good"]
        valid = [(n,i,j,s) for n,(i,j,s) in enumerate(t["cases"]) if good[i] and good[j]]
        print(t["pair"],sum(good),"good",len(valid),"eligible")
        for n,i,j,s in valid:
            pair = [rows[v] for v in t["ix"][2*i:2*i+2]]
            old = pair[0]["p"]
            new = rows[t["ix"][2*j]]["p"]
            a,b = old[s],new[s]
            o = 1-s
            opened,closed = t["opened"][n],t["closed"][n]
            def margin(z):
                return z[b]-z[a]
            for name in ["open","oracle","reverse","wrong_site","private_cos","cross","pool_cos","mark_cos","mark_11","mark_29","mark_47"]:
                if name=="open":
                    z = opened
                elif name in ("oracle","reverse","wrong_site"):
                    z = closed.copy()
                    z[s] = opened[s] if name=="oracle" else t[name][n]
                else:
                    key = "private_cos" if name=="cross" else name
                    z = [opened[k] if (pick(r["scores"][key])==s) != (name=="cross") else closed[k]
                         for k,r in enumerate(pair)]
                if name=="private_cos":
                    assert max(abs(u-v) for x,y in zip(z,t["live"][n]) for u,v in zip(x,y))<.0002
                win = pick(z[s])==b
                keep = pick(z[o])==old[o]
                sums[name].append((win,keep,win and keep,abs(margin(z[o])-margin(closed[o])),
                                   margin(z[s])-margin(closed[s])))
                if len(sys.argv)>2 and name in ("private_cos","oracle","open","cross","reverse"):
                    print(i,j,s,old,new,name,list(map(pick,z)))
    print("target keep joint | other abs drift, target signed shift")
    for name,v in sums.items():
        a,b,c,d,e = zip(*v)
        print(name,sum(a),sum(b),sum(c),round(mean(d),4),round(mean(e),4))

if __name__=="__main__" and "tail" in data:
    edits(data)


def audit_report(records):
    for k in ("oracle","native","facts","endpoint"):
        print(k,sum(pick(r[k])==r["new"] for r in records),
              "misses",[(r["pair"],r["case"]) for r in records if pick(r[k])!=r["new"]])
    print("gate target-read other-read joint off-topic-read mean KL top changes")
    for k in records[0]["scores"]:
        rows = []
        for r in records:
            a,b,c = [pick(v)==r["case"][2] for v in r["scores"][k]]
            joint = a and pick(r["oracle"])==r["new"] and (not b or pick(r["other_open"])==r["other"])
            rows.append((a,b,joint,c,r["kl"]*c,c and r["top"][0]!=r["top"][1]))
        a,b,j,c,d,e = zip(*rows)
        print(k,sum(a),sum(b),sum(j),sum(c),round(mean(d),7),sum(e))
    print("open KL",mean(r["kl"] for r in records),"top",set(tuple(r["top"]) for r in records))

if __name__=="__main__" and "records" in data:
    audit_report(data["records"])

def contrasts(rows):
    for kind in dict.fromkeys(r["kind"] for r in rows):
        pairs = [(r,s) for r,s in zip(rows[::2],rows[1::2])
                 if not r["near"] and r["kind"]==kind and max(r["p"])<=1]
        def gap(r):
            a,b = r["scores"]["pool_cos"]
            return a-b
        print(kind,"paired direction",sum(gap(r)>gap(s) for r,s in pairs),len(pairs))
    collisions = [(r,s) for r,s in zip(rows[::2],rows[1::2]) if r["text"]==s["text"]]
    # Two distinct occupied packets, then exchange their physical connections.
    bank = [(1,0,0),(0,1,0)]
    reads = 0
    for r,s in collisions:
        assert r["s"]!=s["s"]
        for name in r["scores"]:
            a,b = [pick(v["scores"][name]) for v in (r,s)]
            assert a==b and bank[a]!=bank[::-1][a]
            reads += 2
    print(len(collisions),"identical pairs,",reads,"occupied reads, no silence")

if __name__=="__main__" and "tail" in data:
    contrasts(rows)
