"""One blinded comparison of competing regions in the live drawing school."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random

from mendel import shared_picture as dna
from .picture_growth import advance, SEEDS
from .shared_picture import LAB, png, session
from .shared_school import measure, school, subjects, write

ARMS = ("peak","predict","scrambled","informed")
WORLDS = ("neutral","flicker","fixed","linked")


def pixels(r):
    i = 160*(r//40)+2*(r%40)
    return (i,i+1,i+80,i+81)


def locations(train, seed):
    def quiet(r):
        for row in train:
            for k in range(3):
                v = [row["rgb"][3*p+k] for p in pixels(r)]
                if max(v)-min(v)>.12*255:
                    return False
        return True
    candidates = [i for i in range(1600) if quiet(i)]
    return sorted(random.Random(seed+1000).sample(candidates,360))


def expose(rows, mask, world, seed):
    if world not in WORLDS:
        raise ValueError("Unknown experience")
    rng = random.Random(seed+2000)
    signs = [rng.randrange(2) for _ in mask]
    out = []
    for row in rows:
        rgb = row["rgb"].copy()
        for r,sign in zip(mask,signs,strict=True):
            flip = rng.randrange(2) if world=="flicker" else row["ports"][0]%2 if world=="linked" else 0
            for j,p in enumerate(pixels(r)):
                v = 127 if world=="neutral" else 254*(sign^flip^int(j in (1,2)))
                rgb[3*p:3*p+3] = [v]*3
        out.append(dict(ports=row["ports"],rgb=rgb))
    return out


def evaluate(gene, step, exam, mask):
    state = step["saved"]
    event = step["events"][-1]
    if sum(state["leaves"])!=600:
        raise ValueError("Comparison needs equal site budgets")
    stats, drawings = measure(gene,state,exam)
    blocked = {i for r in mask for i in pixels(r)}
    total = sum(abs(v-w) for rgb,t in zip(drawings,exam,strict=True)
                for i,(v,w) in enumerate(zip(rgb,t["rgb"],strict=True)) if i//3 not in blocked)
    return dict(mean=stats["mean"], outside=round(total/(len(exam)*3*(6400-len(blocked))),4),
                teacher=stats["teacher"], own=stats["own"], errors=stats["errors"],
                nuisance=sum(state["leaves"][r] for r in mask),
                divided=[i for i,bit in enumerate(state["leaves"]) if bit],
                merges=event["merges"], protected=event["protectedCount"]), drawings


def trial(seed, arm, world, train, exam, mask, folder):
    gene = dna.developmental(seed,arm)
    batch = expose(train,mask,world,seed)
    if arm=="informed":
        hidden = set(mask)
        batch = dict(rows=batch,blocked=[int(i in hidden) for i in range(1600)])
    step = advance(gene,None,[batch])
    stats, drawings = evaluate(gene,step,exam,mask)
    if seed==11 and arm in ("predict","peak"):
        (folder/f"{world}-{arm}.png").write_bytes(png(drawings[0]))
    if world=="linked" and arm=="predict":
        clean = expose(train,mask,"neutral",seed)
        later = advance(gene,step["saved"],[clean,clean])
        stats["return"],_ = evaluate(gene,later,exam,mask)
        cold = advance(gene,None,[batch,clean,clean])
        if later["saved"]!=cold["saved"]:
            raise ValueError("Warm and cold growth diverged")
        stats["restart"] = True
    if seed==11 and world=="flicker" and arm=="predict":
        write(folder/"pupil.json",dict(gene=gene,saved=step["saved"]))
        saved = json.loads((folder/"pupil.json").read_bytes())["saved"]
        if session(gene,"draw",[[0,0,0]],saved)[0]!=drawings[0]:
            raise ValueError("Cold drawing drift")
    print(seed,world,arm,stats["nuisance"],stats["mean"],stats["outside"],stats["teacher"],flush=True)
    return stats


def run(folder):
    folder.mkdir(parents=True)
    pictures = subjects()
    hashes = [sha256(bytes(c for p in pic for c in p)).hexdigest() for pic in pictures]
    if hashes!=json.loads((LAB/"connected/report.json").read_bytes())["sources"]:
        raise ValueError("Check font and camera")
    train, test = school(pictures)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for seed in SEEDS:
            mask = locations(train,seed)
            exam = expose(test,mask,"neutral",seed)
            jobs = {(w,a):pool.submit(trial,seed,a,w,train,exam,mask,folder)
                    for w in WORLDS for a in ARMS}
            data = {w:{a:jobs[w,a].result() for a in ARMS} for w in WORLDS}
            (folder/f"{seed}.json").write_text(json.dumps(dict(seed=seed,mask=mask,
                    hashes=hashes,results=data),separators=(",",":"))+"\n")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    run(parser.parse_args().folder)
