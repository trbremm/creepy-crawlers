"""Convert a binary wing into pinned strokes and artist-render-v1 instructions."""
from mendel.artist_pair import render


def decompose(rows):
    if not rows or any(len(row)!=len(rows[0]) or set(row)-set(".#") for row in rows):
        raise ValueError("rectangular binary wing required")
    xy=[(x,y) for y,row in enumerate(rows) for x,v in enumerate(row) if v=="#"]
    ids={p:i for i,p in enumerate(xy)}
    adj=[set() for _ in xy]
    for i,(x,y) in enumerate(xy):
        for dx,dy in [(1,0),(0,1),(1,1),(-1,1)]:
            j=ids.get((x+dx,y+dy))
            if j is None or dx and dy and ((x+dx,y) in ids or (x,y+dy) in ids):
                continue
            adj[i].add(j)
            adj[j].add(i)
    anchors=[i for i,a in enumerate(adj) if len(a)!=2]
    edges={(i,j) for i,a in enumerate(adj) for j in a if i<j}
    remaining=edges.copy()
    paths=[]
    for start in anchors+list(range(len(xy))):
        for v in sorted(adj[start]):
            path=[start]
            while tuple(sorted((path[-1],v))) in remaining:
                remaining.remove(tuple(sorted((path[-1],v))))
                path.append(v)
                if v==start or len(adj[v])!=2:
                    break
                v,=adj[v]-{path[-2]}
            if len(path)>1:
                paths.append(path)
    assert not remaining and sum(len(p)-1 for p in paths)==len(edges)
    return dict(xy=xy,paths=paths,pins=anchors)


def compile_wing(rows):
    graph=decompose(rows)
    jobs=[]
    # Predict each vertex from its two neighbours. Code only departure
    # from that chord. The two axes use the same signed tissue.
    for path in graph["paths"]:
        if len(path)<4:
            continue
        for axis in (0,1):
            values=[graph["xy"][i][axis] for i in path]
            detail=[b-(a+c)/2 for a,b,c in zip(values,values[1:],values[2:])]
            jobs.append(dict(axis=axis,vertices=path[1:-1],
                             channels=[[v,0] for v in detail],recipe=render(list(range(len(detail))))))
    count=sum(len(p)-1 for p in graph["paths"])
    # The paper has no pressure readings. Repeat an identical four-sample
    # nib across each edge. Every edge gets its own fine pressure contacts.
    jobs.append(dict(axis=2,channels=[[0,v] for _ in range(count) for v in (.40,.80,.80,.40)],
                     recipe=render(list(range(4*count)))))
    return dict(graph,jobs=jobs)
