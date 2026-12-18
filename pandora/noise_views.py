"""Paired exposure controls. The second view can affect placement only."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from mendel import shared_picture as dna
from .picture_noise import expose, evaluate, locations
from .picture_growth import advance, SEEDS
from .shared_school import subjects, school, write, png
from .shared_picture import LAB


def shift(row):
    pixels = row["rgb"]
    moved = []
    for y in range(80):
        start = y*240
        moved.extend([255]*3+pixels[start:start+237])
    return dict(ports=row["ports"],rgb=moved)


def paired(train, mask, seed, condition):
    original = expose(train,mask,"linked",seed)
    if condition=="repeat":
        other = original
    elif condition in ("fresh","moving"):
        rows = [shift(row) for row in train] if condition=="moving" else train
        other = expose(rows,mask,"flicker",seed+4000)
    else:
        raise ValueError("Invalid camera")
    return dict(rows=original,views=[r["rgb"] for r in other])


def trial(seed, arm, condition, batch, exam, mask, folder):
    gene = dna.developmental(seed,arm)
    step = advance(gene,None,[batch])
    stats, drawings = evaluate(gene,step,exam,mask)
    if seed==11:
        (folder/f"{condition}-{arm}.png").write_bytes(png(drawings[0]))
        if arm=="agreement" and condition=="fresh":
            write(folder/"pupil.json",dict(gene=gene,saved=step["saved"]))
    print(seed,condition,arm,stats["nuisance"],stats["mean"],stats["teacher"],flush=True)
    return stats


def run(folder):
    folder.mkdir(parents=True)
    pictures = subjects()
    hashes = [sha256(bytes(c for p in pic for c in p)).hexdigest() for pic in pictures]
    if hashes!=json.loads((LAB/"connected/report.json").read_bytes())["sources"]:
        raise ValueError("Camera changed")
    train, test = school(pictures)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for seed in SEEDS:
            mask = locations(train,seed)
            exam = expose(test,mask,"neutral",seed)
            jobs = {}
            for condition in ("repeat","fresh","moving"):
                batch = paired(train,mask,seed,condition)
                for arm in ("agreement","average"):
                    jobs[condition+"-"+arm] = pool.submit(trial,seed,arm,condition,batch,exam,mask,folder)
            (folder/f"{seed}.json").write_text(json.dumps({k:v.result() for k,v in jobs.items()},
                                                          separators=(",",":"))+"\n")


if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]))
