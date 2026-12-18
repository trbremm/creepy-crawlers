"""Only requested first-view IDs get replies."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random

from mendel import shared_picture as dna
from .picture_growth import advance, SEEDS
from .picture_noise import locations, expose, evaluate, pixels
from .shared_picture import session, LAB, png
from .shared_school import subjects, school, write


def camera(train, seed):
    mask = locations(train, seed+9000)
    rng = random.Random(seed+8000)
    pattern = [(r, rng.choice((1,2)), rng.randrange(2)) for r in mask]
    original = list(train)
    rng.shuffle(original)
    first = expose(original, mask, "neutral", seed)
    affected = []
    for i, row in enumerate(first):
        if row["ports"][0] == SEEDS.index(seed):
            affected.append(i)
            for r,axis,sign in pattern:
                for j,p in enumerate(pixels(r)):
                    row["rgb"][3*p:3*p+3] = [254*(sign^int(bool(j&axis)))]*3

    def reveal(i, condition):
        if condition=="repeat":
            return first[i]["rgb"]
        rgb = original[i]["rgb"].copy()
        if condition=="moving":
            rgb = rgb[240:]+[255]*240
        elif condition!="fresh":
            raise ValueError(condition)
        flips = random.Random(7000+100*seed+i)
        for r in mask:
            inverse = flips.randrange(2)
            for p in pixels(r):
                v = first[i]["rgb"][3*p]
                rgb[3*p:3*p+3] = [254-v if inverse else v]*3
        return rgb
    return mask, first, affected, reveal


def freeze(gene, first):
    # This process has no access to the camera or the examination.
    def ask(price, **kwargs):
        return session(gene,"request",dict(rows=[dict(rgb=r["rgb"]) for r in first],
                                           price=price),**kwargs)
    decision = ask(.08)
    if decision != ask(.08):
        raise ValueError("cold request drift")
    return dict(live=decision,free=ask(0),high=ask(.4),cut=ask(.08,split=True),
                raw=ask(.08,mode="direct"))


def run(folder):
    folder.mkdir(parents=True)
    pictures = subjects()
    hashes = [sha256(bytes(c for p in pic for c in p)).hexdigest() for pic in pictures]
    if hashes != json.loads((LAB/"connected/report.json").read_bytes())["sources"]:
        raise ValueError("camera changed")
    train, test = school(pictures)
    for seed in SEEDS:
        gene = dna.developmental(seed,"ask")
        mask, first, affected, reveal = camera(train,seed)
        requests = freeze(gene,first)
        plans = {k:v["ids"] for k,v in requests.items()}
        plans.update(none=[],all=list(range(24)))
        for j in range(3):
            plans[f"random{j}"] = sorted(random.Random(seed+5000+j).sample(range(24),len(plans["live"])))
        write(folder/f"{seed}-requests.json",dict(requests=requests,plans=plans,
              first_sha256=sha256(bytes(v for row in first for v in row["rgb"])).hexdigest()))
        exam = expose(test,mask,"neutral",seed)

        def trial(key):
            condition, ids = key
            views = [reveal(i,condition) if i in ids else None for i in range(24)]
            step = advance(gene,None,[dict(rows=first,views=views)])
            stats, drawings = evaluate(gene,step,exam,mask)
            if seed==11 and condition=="fresh":
                for name in ("live","none","random0"):
                    if list(ids)==plans[name]:
                        (folder/f"{name}.png").write_bytes(png(drawings[0]))
                if list(ids)==plans["live"]:
                    write(folder/"pupil.json",dict(gene=gene,saved=step["saved"]))
            return stats

        jobs = {}
        results = {}
        with ThreadPoolExecutor(max_workers=3) as pool:
            for condition in ("fresh","moving","repeat"):
                results[condition] = {}
                for name,ids in plans.items():
                    key = (condition,tuple(ids))
                    if key not in jobs:
                        jobs[key] = pool.submit(trial,key)
                    results[condition][name] = jobs[key]
            for arms in results.values():
                for name,job in arms.items():
                    cost = dict(free=0,high=.4).get(name,.08)*len(plans[name])
                    arms[name] = dict(job.result(),cost=cost,loss=round(job.result()["mean"]+cost,5))
        data = dict(mask=mask,affected=affected,results=results)
        (folder/f"{seed}.json").write_text(json.dumps(data,separators=(",",":"))+"\n")
        print(seed, {k:len(v) for k,v in plans.items()},flush=True)


if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]))
