"""Cross frozen pressure pupils with new chamber geometries."""
import json
from pandora.pressure_duet import ROOT, SEEDS, cases, offline, summary, task

ARMS = {
    "original": {},
    "straight": {"geometry": dict(kind="straight")},
    "raw": {"geometry": dict(kind="raw")},
    "junction": {"geometry": dict(kind="junction")},
    "left": {"geometry": dict(kind="junction", offset=-.4)},
    "right": {"geometry": dict(kind="junction", offset=.4)},
    "mirror": {"geometry": dict(kind="junction", offset=.4)},
    "local_left": {"geometry": dict(kind="local", offset=-.4)},
    "local_right": {"geometry": dict(kind="local", offset=.4)},
    "locked": {"geometry": dict(kind="junction"), "lock": True},
}


def audit():
    worlds = cases(364904, 160)
    flipped = [{k: w[k][::-1] for k in ("first", "second")} for w in worlds]
    scores = {}
    for seed in SEEDS:
        pupil = json.loads((ROOT/f"gauss/pressure-value/pupil-{seed}.json").read_bytes())
        jobs = [task(flipped if name=="mirror" else worlds, saved=pupil["state"], cut=cut)
                for name,cut in ARMS.items()]
        results = offline(pupil["gene"],jobs)
        rows = {name:r["rows"] for name,r in zip(ARMS,results,strict=True)}
        if any(r["state"]["weights"]!=pupil["state"]["weights"] for r in results):
            raise ValueError("Frozen weights changed")
        for a,b in (("original","straight"),("left","mirror")):
            for x,y in zip(rows[a],rows[b],strict=True):
                if (x["report"],x["bought"])!=(y["report"],y["bought"]):
                    raise ValueError("Changed choice on equivalent geometry")
                for u,v in zip(x["trace"],y["trace"],strict=True):
                    if max(abs(i-j) for i,j in zip(u["field"],v["field"]))>1e-10:
                        raise ValueError("Changed gauge on equivalent geometry")
        scores[seed] = {k:summary(worlds,r) for k,r in rows.items()}
        for k,r in rows.items():
            scores[seed][k]["misses"] = [i for i,(w,x) in enumerate(zip(worlds,r))
                                         if w["target"]!=x["report"]]
    return scores


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
