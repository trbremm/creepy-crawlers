"""An optimistic position-only score on the balanced streams."""
from collections import defaultdict
import json
from .meaning import SEEDS, schedule, targets, pair


def bound(seed,reverse):
    groups=defaultdict(list)
    for kind,q in schedule(seed):
        if kind!="balanced":
            continue
        stream=q["stream"]
        choices=[pair(stream[j-1])+[stream[j]&1] for j in range(len(stream)-1,0,-1)]
        for cue,y in zip(q["cues"],targets(stream,q["cues"],reverse),strict=True):
            groups[cue,len(choices)].append([int(p==y) for p in choices])
    records=[]
    for (cue,n),rows in sorted(groups.items()):
        hits=list(map(sum,zip(*rows,strict=True)))
        records.append(dict(cue=cue,length=n,queries=len(rows),best=max(hits),
                            rank=hits.index(max(hits))+1))
    return records


if __name__=="__main__":
    print(json.dumps({f"{s}-{int(r)}":bound(s,r) for s in SEEDS for r in (False,True)},indent=2))
