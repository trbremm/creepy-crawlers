"""Paired teacher intervention. The isolated brain never gets a mask or color rule."""
import itertools
from mendel import shared_picture as dna
from .shared_picture import session, png
from .shared_school import subjects, measure, scene, write
from .shared_probe import exposures


def lessons(pictures, vary):
    white = (255,255,255)
    mask = [g-max(r,b)>15 for r,g,b in pictures[0]]
    clean = [[white if flag else p for flag,p in zip(mask,pictures[0])],
             *pictures[1:],[white]*4096]
    field = [[grass if cover else p for p,cover,grass in zip(pic,mask,pictures[0])]
             for pic in clean]
    train, exam = [], []
    for i,j,k,b in itertools.product(range(5),range(3),range(3),range(2)):
        held = k==(i+j)%3
        if not vary and not held:
            b = int(i==0)
        rgb = scene(field if b else clean, [i,j,k])
        (exam if held else train).append(dict(ports=[i,j,k,b],rgb=rgb))
    return train, exam


def experiment(folder):
    folder.mkdir(parents=True)
    pictures = subjects()
    _,probes = exposures()
    report = []
    for seed in (11,29,47):
        gene = dna.write(seed,background=True)
        for vary in (True, False):
            train, exam = lessons(pictures, vary)
            saved = session(gene,"school",train)
            readings = session(gene,"describe",list(probes.values()),saved)
            external = {k:v["ports"] for k,v in zip(probes,readings,strict=True)}
            stats, drawn = measure(gene,saved,exam)
            original = [i for i,t in enumerate(exam) if t["ports"][0]<4 and
                        t["ports"][3]==int(t["ports"][0]==0)]
            kept = [sum(stats["captions"][i+offset]==exam[i]["ports"] for i in original)
                    for offset in (0,len(exam))]
            result = dict(seed=seed, vary=vary, probes=external, kept=kept,
                          held=[t["ports"] for t in exam], **stats)
            report.append(result)
            if seed==11 and vary:
                write(folder/"pupil.json",dict(gene=gene,saved=saved))
                for i in (0,1,4,5,10,11,25):
                    (folder/f"scene-{i}.png").write_bytes(png(drawn[i]))
            print(seed,vary,external,kept,stats["teacher"],stats["own"],stats["mean"],flush=True)
            write(folder/"report.json",report)


if __name__=="__main__":
    import sys
    from pathlib import Path
    experiment(Path(sys.argv[1]))
