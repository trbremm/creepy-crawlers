"""Half ink, shared prefix, eight proof impressions per turn."""
import json
import sys
from .ink_duet import ROOT,play,unpack,spaces,save,SEEDS

REST="rest" in sys.argv
HOME=ROOT/"escher/ink"/("rest" if REST else "inquiry")
MODES=("cut","flat","scramble","tree")+(("clock",) if REST else ())


def trial(shape,seed):
    rows=play(seed,shape,MODES,11 if REST else 10)
    base=rows["cut"]
    results={}
    for mode,row in rows.items():
        assert row["log"][:24]==base["log"][:24]
        assert row["snap"][:4]==base["snap"][:4]
        assert row["log"][24]["answers"]==base["log"][24]["answers"]
        assert all(len(q["answers"])==8 for q in row["log"][24:])
        w,h=row["w"],row["h"]
        pins=unpack(row["pins"],w,h)
        frames=[]
        for snap in row["snap"]:
            mask=unpack(snap["ink"],w,h)
            assert mask.sum()==snap["budget"] and mask.max()==1
            frames.append(dict(t=snap["t"],budget=snap["budget"],
                missing=int((pins*(1-mask)).sum()),cells=[spaces(mask,k) for k in (2,3,4)]))
        offsets=[spaces(mask[y:,x:],3) for y in range(3) for x in range(3)]
        results[mode]=dict(frames=frames,offsets=offsets,
            rests=sum(bool(q.get("rest")) for q in row["log"]),changed=sum(q["pick"]!=r["pick"] for q,r in zip(row["log"][24:],base["log"][24:])))
    print(shape,seed,{k:(v["frames"][-1],round(sum(v["offsets"])/9,2)) for k,v in results.items()},flush=True)
    return rows,results


if __name__=="__main__":
    HOME.mkdir(exist_ok=True,parents=True)
    out={}
    for shape in ("Comet","Reed"):
        out[shape]={}
        for seed in SEEDS:
            rows,stats=trial(shape,seed)
            if shape=="Comet" and seed==11:
                old=json.loads((HOME.parent/"relation/plates.json").read_bytes())["both"]
                assert all(a["ink"]==b["ink"] for a,b in zip(rows["cut"]["snap"][:3],old["snap"]))
                save(HOME/"plates.json",rows)
            out[shape][seed]=stats
            save(HOME/"scores.json",out)
