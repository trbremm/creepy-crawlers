"""Run a disconnected lifetime. The examiner never votes on a live change."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from mendel import shared_picture as dna
from .shared_picture import LAB, session, png, read_png, caption
from .shared_school import subjects, school, measure, write

ARMS = ("adaptive","retain","full","small","displaced")
SEEDS = (11,29,47)


def coarse(rows):
    out = []
    for row in rows:
        rgb = row["rgb"].copy()
        for y in range(0,80,2):
            for x in range(0,80,2):
                for k in range(3):
                    a = 3*(y*80+x)+k
                    indices = (a,a+3,a+240,a+243)
                    color = (sum(rgb[i] for i in indices)+2)//4
                    for i in indices:
                        rgb[i] = color
        out.append(dict(ports=row["ports"],rgb=rgb))
    return out


def advance(gene, saved, intervals):
    return session(gene,"life",intervals,saved)


def lifetime(seed, arm, train, exam, folder, masks=None):
    gene = dna.developmental(seed,arm)
    smooth = coarse(train)
    phases = [train,smooth,smooth,train]
    if arm=="displaced":
        phases = [dict(rows=rows,control=mask) for rows,mask in zip(phases,masks,strict=True)]
    saved = None
    events, scores = [], {}
    for i, rows in enumerate(phases):
        step = advance(gene,saved,[rows])
        saved = step["saved"]
        event, = step["events"]
        events.append(event)
        if i==1:
            continue
        stats, drawings = measure(gene,saved,exam)
        if i==2:
            stats["matched"],_ = measure(gene,saved,coarse(exam))
        scores[str(i)] = stats
        if arm=="adaptive" and seed==11:
            (folder/f"puppy-{i}.png").write_bytes(png(drawings[0]))
            (folder/f"blue-{i}.png").write_bytes(png(drawings[2]))
            if i==0:
                first = saved
            if i==3:
                write(folder/"pupil.json",dict(gene=gene,saved=saved))
                state = json.loads((folder/"pupil.json").read_bytes())
                reloaded = session(state["gene"],"draw",[row["ports"] for row in exam],state["saved"])
                if reloaded!=drawings:
                    raise ValueError("Restart drift")
                pixels = [read_png(folder/f"{key}-3.png") for key in ("puppy","blue")]
                desc = session(gene,"describe",pixels,state["saved"])
                write(folder/"readings.json",[dict(text=caption(r["ports"]),**r) for r in desc])
        print(seed,arm,i,event["after"]["sites"],stats["mean"],stats["teacher"],stats["own"],flush=True)
    if arm=="adaptive":
        uninterrupted = advance(gene,None,phases)
        if uninterrupted["events"]!=events or uninterrupted["saved"]!=saved:
            raise ValueError("Cold continuation diverged")
        if seed==11:
            steady = advance(gene,first,[train,train])
            write(folder/"steady.json",steady["events"])
    if arm=="displaced":
        if any(sum(e["leaves"])!=sum(mask) for e,mask in zip(events,masks,strict=True)):
            raise ValueError("Unequal allocation")
    report = dict(seed=seed,arm=arm,events=events,scores=scores,
                  restartChecked=arm=="adaptive",checkpointBytes=len(json.dumps(saved)))
    (folder/f"{seed}-{arm}.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    return [e["leaves"] for e in events]


def run(folder):
    folder.mkdir(parents=True)
    pictures = subjects()
    hashes = [sha256(bytes(c for p in pic for c in p)).hexdigest() for pic in pictures]
    if hashes!=json.loads((LAB/"connected/report.json").read_bytes())["sources"]:
        raise ValueError("Check the source browser and font before comparing with #301")
    train, exam = school(pictures)
    write(folder/"sources.json",hashes)
    # Independent organisms. The matched displacement control alone uses
    # the corresponding adaptive topology and cannot affect the adaptive run.
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {s: pool.submit(lifetime,s,"adaptive",train,exam,folder) for s in SEEDS}
        controls = [pool.submit(lifetime,s,arm,train,exam,folder)
                    for arm in ("small","retain","full") for s in SEEDS]
        for s in SEEDS:
            controls.append(pool.submit(lifetime,s,"displaced",train,exam,folder,futures[s].result()))
        for task in controls:
            task.result()


def rare(folder):
    folder.mkdir(parents=True)
    train, exam = school(subjects())
    gene = dna.developmental(11)
    first = advance(gene,None,[train])["saved"]
    others = coarse([t for t in train if t["ports"][0]!=0])
    rows = others+others[:6]
    data = {}
    for arm in ("adaptive","unprotected"):
        child = dna.developmental(11,arm)
        step = advance(child,first,[rows,rows])
        stats, drawings = measure(child,step["saved"],exam)
        (folder/f"{arm}.png").write_bytes(png(drawings[0]))
        data[arm] = dict(events=step["events"],scores=stats)
        print(arm,step["events"][-1]["protectedCount"],stats["errors"][:3],stats["teacher"])
    write(folder/"rare.json",data)

def shuffled(folder):
    import random
    guard = json.loads((folder/"rare.json").read_bytes())["adaptive"]
    train, exam = school(subjects())
    gene = dna.developmental(11)
    first = advance(gene,None,[train])["saved"]
    others = coarse([t for t in train if t["ports"][0]!=0])
    rows = others+others[:6]
    second = advance(gene,first,[rows])["saved"]
    count = sum(guard["events"][-1]["leaves"])
    choices = [i for i,v in enumerate(second["leaves"]) if v]
    data = {}
    for seed in (151,157,163):
        kept = set(random.Random(seed).sample(choices,count))
        # The displacement arm shifts by half a frame. Undo that permutation
        # on the independently sampled mask, preserving eligibility.
        mask = [int(i in kept) for i in range(len(first["leaves"]))]
        half = len(mask)//2
        child = dna.developmental(11,"displaced")
        step = advance(child,second,[dict(rows=rows,control=mask[half:]+mask[:half])])
        if step["saved"]["leaves"] != mask:
            raise ValueError("Eligibility mismatch")
        stats,_ = measure(child,step["saved"],exam)
        data[seed] = dict(events=step["events"],scores=stats)
        print(seed,stats["errors"][:3],stats["teacher"],flush=True)
    write(folder/"random.json",data)


def raise_pupil(opts):
    state = (json.loads(opts.resume.read_bytes()) if opts.resume else
             dict(gene=dna.developmental(11),saved=None))
    gene = state["gene"]
    if dna.grow(gene)["gene"].get("development",{}).get("arm")!="adaptive":
        raise ValueError("Use a developmental pupil with adaptive contacts")
    opts.folder.mkdir(parents=True)
    train, exam = school(subjects())
    smooth = coarse(train)
    trace = []
    for i, lesson in enumerate(opts.lessons):
        step = advance(gene,state["saved"],[train if lesson=="clear" else smooth])
        state["saved"] = step["saved"]
        event, = step["events"]
        draw, = session(gene,"draw",[[0,0,0]],state["saved"])
        path = opts.folder/f"puppy-{i}.png"
        path.write_bytes(png(draw))
        read, = session(gene,"describe",[read_png(path)],state["saved"])
        trace.append(dict(**event,lesson=lesson,caption=caption(read["ports"])))
        print(lesson,event["after"]["sites"],trace[-1]["caption"],flush=True)
        write(opts.folder/"pupil.json",state)
        write(opts.folder/"history.json",trace)
    scores,_ = measure(gene,state["saved"],exam)
    write(opts.folder/"exam.json",scores)


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    opts = parser.parse_args()
    run(opts.folder)
    rare(opts.folder/"rare")
    shuffled(opts.folder/"rare")
