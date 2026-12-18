"""Credit tissue separately for gate discrimination and ordered rendering."""
from pathlib import Path
import sys
import json
import numpy as np
from .artist_pair import offline, save, SEEDS
from .duet import panel, oracle
from davinci.ink_graph import route


def trial(seed,out):
    saved=json.loads((out/f"{seed}-contacts.json").read_bytes())
    art=json.loads((out/f"{seed}-route.json").read_bytes())["art"]
    recipe=art["edits"][0]["recipe"]
    reference=oracle(art["channels"],recipe["route"],recipe)
    cases=list(panel())
    windows=[w for c in cases for w in c["windows"]]
    jobs=[]
    arms=["live","birth","equal","pool","motor","split","amplitude"]
    for arm in arms:
        cut=dict(power=arm!="amplitude")
        if arm in ("pool","motor","split","equal"):
            cut[arm]=True
        state=dict(saved=None if arm=="birth" else saved,cut=cut)
        jobs.extend([dict(**state,gates=windows),
                     dict(**state,painting=dict(recipe=recipe,channels=art["channels"]))])
    rows=iter(offline(seed,jobs))
    result={}
    for arm in arms:
        bits=iter(next(rows))
        correct=0
        for c in cases:
            flips=[next(bits) for _ in range(c["n"]-1)]
            ids=c["paths"][0]
            correct+=route(c["layers"],ids[0],flips)==ids
        err=float(np.max(abs(reference-next(rows))))
        result[arm]=dict(routes=correct,editError=err)
    assert result["live"]["editError"]<1e-10
    assert all(result[a]["editError"]>1e-10 for a in arms[1:])
    print(seed,result,flush=True)
    return result


if __name__=="__main__":
    out=Path(sys.argv[1])
    save(out/"cuts.json",{s:trial(s,out) for s in SEEDS})
