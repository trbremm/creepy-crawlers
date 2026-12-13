"""Recount spatial support directly, verify disturbance design and all first hits."""
from .pascal_widths import dataset, KINDS, DROPS, ROOT, json, np


def check():
    results = json.loads((ROOT/"results/pascal_widths.json").read_text())
    x, cases = dataset()
    assert results["cases"] == cases
    for i in range(0,len(cases),4):
        patch,single,total,cluster = x[:,i:i+4,:].transpose(1,0,2)
        assert np.max(np.abs(patch.sum(axis=1)-total.sum(axis=1)))<1e-12
        assert np.count_nonzero(np.any(cluster!=patch,axis=1))==8
    for name,arm in results["arms"].items():
        h = arm["threshold"]
        alarms = [next((i for i,v in enumerate(trace) if v>h),80)
                  for trace in zip(*arm["scores"],strict=True)]
        assert alarms == arm["alarms"]
        if name in ("active2","active3"):
            active = np.abs(x)>h
            count = sum(np.pad(active.astype(int),((0,0),(0,0),(i,4-i)))[:,:,2:19]
                        for i in range(5))
            run = np.zeros(count.shape[1:],int)
            first = np.full(len(cases),80)
            for tick in range(76):
                run = (run+1)*(count[tick]>=int(name[-1]))
                first[(first==80)&(run.max(axis=1)>=4)] = tick+4
            assert alarms==first.tolist()
        print(name)
        for width in (3,5,7):
            runs = [arm["rows"][f"{width}_{drop}"] for drop in DROPS]
            print(width, [r["patch"] for r in runs], "false",
                  [sum(r[k] for r in runs) for k in KINDS[1:]])
        positives = [i for i,c in enumerate(cases) if c["kind"]=="patch"]
        hits = sum(7<=alarms[i]-cases[i]["start"]<16 for i in positives)
        rejected = sum(t==80 and c["kind"]!="patch" for t,c in zip(alarms,cases))
        assert abs((hits/270+rejected/810)/2-arm["balanced"])<1e-12
        if name=="active2":
            print("Miss strengths", sorted({abs(cases[i]["strength"]) for i in positives
                  if not 7<=alarms[i]-cases[i]["start"]<16}))


if __name__=="__main__":
    check()
