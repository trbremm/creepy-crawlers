"""A second school from the isolated cause. Grade escape separately."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from .hive_school import call, put, room, SEEDS, sha256


def sequence(rows):
    return call(["node", "--permission", "--allow-fs-read=pandora/hive_school.mjs",
                 "--allow-fs-read=docs/recursive-hive", "pandora/hive_school.mjs", "rebuild"],
                [{k:r[k] for k in ("mask","places","stalls")} for r in rows])


def grow(job):
    folder,seed,proposal=job
    data=(folder/f"{seed}-hive"/"1.json").read_text(encoding="utf8")
    nursery=json.loads((folder/f"{seed}-hive"/"lessons.json").read_bytes())[0]
    if sha256(data.encode()).hexdigest()!=nursery["checkpoint"]:
        raise ValueError("Nursery changed")
    prior=json.loads(data)
    common=[]
    for mask in proposal["schedule"][1:4]:
        result=room(seed,mask,prior)
        prior=result["state"]
        common.append(result["row"])
    record=dict(seed=seed,proposal=proposal,common=common)
    for arm in ("centre","practice"):
        state=prior
        record[arm]=[]
        for mask in proposal["schedule"][4:]:
            r=room(seed,mask,state,practice=arm=="practice")
            state=r["state"]
            record[arm].append(r["row"])
        if state["tick"]!=1080:
            raise ValueError("Unequal exposure")
        data=json.dumps(state,allow_nan=False)
        put(folder/f"{seed}-{arm}.json",data)
        record[arm+"Hash"]=sha256(data.encode()).hexdigest()
    print(seed,proposal,flush=True)
    return record


def probe(job):
    folder,seed,arm,offset=job
    prior=None
    if arm not in ("passive","newborn"):
        if arm=="hive":
            path=folder/f"{seed}-hive"/"6.json"
            expected=json.loads((path.parent/"lessons.json").read_bytes())[-1]["checkpoint"]
        else:
            path=folder/f"{seed}-{arm}.json"
            expected=next(r[arm+"Hash"] for r in json.loads((folder/"rebuild.json").read_bytes()) if r["seed"]==seed)
        data=path.read_text(encoding="utf8")
        if sha256(data.encode()).hexdigest()!=expected:
            raise ValueError("Bad checkpoint")
        prior=json.loads(data)
    def test(corner):
        return room(seed,7,prior,offset,arm=="passive",corner)["row"]
    return dict(seed=seed,arm=arm,offset=offset,centre=test(False),corner=test(True))


if __name__=="__main__":
    folder=Path(sys.argv[1])
    forks=json.loads((folder/"forks.json").read_bytes())
    jobs=[(folder,r["seed"],sequence(r["rows"])) for r in forks]
    if any(not j[2]["schedule"] for j in jobs):
        raise ValueError("No unique prerequisite. Keep this school open.")
    with ThreadPoolExecutor(max_workers=3) as pool:
        put(folder/"rebuild.json",json.dumps(list(pool.map(grow,jobs)),indent=2))
        tests=[(folder,s,a,o) for s in SEEDS for a in ("practice","centre","hive","newborn","passive")
               for o in [(.014,.038),(-.023,-.047)]]
        put(folder/"transfer.json",json.dumps(list(pool.map(probe,tests)),indent=2))
