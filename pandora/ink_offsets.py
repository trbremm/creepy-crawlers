"""Print registration sensitivity. Run after generating triad."""
import json
from .ink_duet import ROOT, unpack, play, spaces, save, score


def offsets(v):
    mask=unpack(v["snap"][-1]["ink"],v["w"],v["h"])
    return {str(k):[spaces(mask[y:,x:],k) for y in range(k) for x in range(k)] for k in (3,4)}


if __name__=="__main__":
    import sys
    keyname=sys.argv[1] if len(sys.argv)>1 else "triad"
    folder=ROOT/"escher/ink"/keyname
    stored=json.loads((folder/"plates.json").read_bytes())
    scores=json.loads((folder/"scores.json").read_bytes())
    result={}
    for shape,seeds in scores.items():
        result[shape]={}
        for seed,arms in seeds.items():
            runs=play(int(seed),shape,list(arms),9 if keyname=="future" else 8 if keyname=="relation" else 7 if keyname=="tiles" else 6)
            if shape=="Comet" and seed=="11":
                assert stored==runs
            for key,v in runs.items():
                assert score(v)==arms[key] and all(s["missing"]==0 for s in arms[key])
            result[shape][seed]={key:offsets(v) for key,v in runs.items()}
            print(shape,seed,{key:[round(sum(row)/len(row),2) for row in a.values()]
                              for key,a in result[shape][seed].items()},flush=True)
    save(folder/"offsets.json",result)
