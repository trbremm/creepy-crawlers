"""Assign complete runs to supplied landmarks by graph distance."""
from collections import deque
from mendel.artist_pair import render


def regions(plate):
    landmarks={"upper":[15,0],"lower":[6,18],"root":[0,9]}
    adj=[set() for _ in plate["xy"]]
    for path in plate["paths"]:
        for i,j in zip(path,path[1:]):
            adj[i].add(j)
            adj[j].add(i)

    def distances(point):
        origin=plate["xy"].index(point)
        d={origin:0}
        queue=deque([origin])
        while queue:
            i=queue.popleft()
            for j in adj[i]:
                if j not in d:
                    d[j]=d[i]+1
                    queue.append(j)
        return d

    costs={k:distances(p) for k,p in landmarks.items()}
    parts={k:dict(jobs=[],samples=[]) for k in landmarks}
    offset=0
    for path in plate["paths"]:
        region=min(costs,key=lambda k:sum(costs[k][i] for i in path))
        part=parts[region]
        part["jobs"].extend(i for i,j in enumerate(plate["jobs"][:-1]) if j["vertices"]==path[1:-1])
        end=offset+4*(len(path)-1)
        part["samples"].extend(range(offset,end))
        offset=end
    assert sorted(i for p in parts.values() for i in p["jobs"])==list(range(len(plate["jobs"])-1))
    assert sorted(i for p in parts.values() for i in p["samples"])==list(range(offset))
    gains={"bold":dict(contour=0,material=1.65,texture=0),
           "fine":dict(contour=1.85,material=.7,texture=1.35),"base":{}}
    for part in parts.values():
        part["recipes"]={key:render(list(range(len(part["samples"]))),**params) for key,params in gains.items()}
    return dict(landmarks=landmarks,parts=parts,
                modes=dict(upper=["bold","base"],lower=["base","fine"],
                           split=["bold","fine"],swap=["fine","bold"]))
