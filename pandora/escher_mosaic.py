"""Run python -m pandora.escher_mosaic OUT. No network or model dependency."""
import json
from pathlib import Path
import random
import subprocess
import sys
from mendel import cajal, escher
from .escher_vision import session, WORKER, ROOT, SEEDS, node_env

NAMES = ["Closed", "Open top", "Open right", "Open bottom", "Open left"]


def family(w,h,x,y,step=False):
    # The world supplies filled outlines, not the repair or reader.
    corners = {0, w-1, 5*(h-1), 5*(h-1)+w-1}
    sides = [set(range(1,w-1)), {5*i+w-1 for i in range(1,h-1)},
             {5*(h-1)+i for i in range(1,w-1)}, {5*i for i in range(1,h-1)}]
    outline = corners.union(*sides)
    if step:
        outline.remove(0)
        outline.add(6)
    for label, opening in enumerate([set(),*sides]):
        if step and label in (1,4):
            continue  # keep the new corner connected
        yield [int(i-5*y-x in outline-opening) for i in range(25)], label


def edits(frame):
    yield "clean", None, frame
    for i,bit in enumerate(frame):
        if not bit:
            continue
        row = frame.copy()
        row[i] = 0
        horizontal = i%5 in (1,2,3) and frame[i-1] and frame[i+1]
        vertical = 5<=i<20 and frame[i-5] and frame[i+5]
        yield "straight" if horizontal or vertical else "other", i, row


def school():
    return [spec for n in (4,5) for x in range(6-n) for y in range(6-n)
            for spec in family(n,n,x,y)]


def lessons(forms, bends=False):
    # The teacher knows which pixel was lifted only during practice.
    rows = set()
    for frame,_ in forms:
        for kind,gap,damaged in edits(frame):
            if kind=="other" and not bends:
                continue
            for i,v in enumerate(damaged):
                if v:
                    continue
                patch = [0]*25
                for j,bit in enumerate(damaged):
                    dx,dy = j%5-i%5, j//5-i//5
                    if abs(dx)<=1 and abs(dy)<=1:
                        patch[12+dx+5*dy] = bit
                label = (1 if patch[11] and patch[13] else 2) if i==gap else 0
                if i==gap and kind=="other":
                    arms = tuple(j for j in (7,11,13,17) if patch[j])
                    label = {(7,11):3,(7,13):4,(11,17):5,(13,17):6}.get(arms,0)
                rows.add((tuple(patch),label))
    return sorted(rows)


def exam():
    for name,w,h in [("wide",5,4),("tall",4,5),("step",5,5)]:
        for x in range(6-w):
            for y in range(6-h):
                for frame,label in family(w,h,x,y,name=="step"):
                    for kind,gap,pixels in edits(frame):
                        yield dict(shape=name,kind=kind,label=label,frame=frame,gap=gap,pixels=pixels)


def orbit(frame):
    for _ in range(4):
        yield tuple(frame)
        yield tuple(frame[i] for y in range(5) for i in range(5*y+4,5*y-1,-1))
        frame = [frame[20-5*(i%5)+i//5] for i in range(25)]


def worker(board,jobs):
    escher.say_back(board)
    files = ["pandora/escher_mosaic.mjs","volumes/escher.mjs","volumes/voice.mjs"]
    script = WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd = ["node","--permission",*["--allow-fs-read="+f for f in files],
           "--input-type=module","-e",script]
    reply = json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
                       input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not reply["attempts"]
    return reply["results"]


def save(path,data):
    path.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="utf8",newline="\n")
    return json.loads(path.read_text(encoding="utf8"))


def grow(seed,out):
    gene = escher.retina(seed)
    board = escher.grow(gene)
    rng = random.Random(seed)
    def repeat(rows):
        return [r for _ in range(60) for r in rng.sample(rows,len(rows))]
    ink = repeat(lessons(school()))
    pen,reader,birth = session(board,[dict(lessons=ink),dict(lessons=repeat(school())),
                                      dict(lessons=ink,freeze=True)])
    return save(out/f"{seed}-memory.json",dict(gene=gene,ink=pen["state"],
                reader=reader["state"],birth=birth["state"]))


def extension(seed, memory, cases, out):
    gene = escher.contrast(seed)
    board = escher.grow(gene)
    rng = random.Random(seed)
    rows = lessons(school(), True)
    trials = [r for _ in range(60) for r in rng.sample(rows,len(rows))]
    pen, = session(board,[dict(lessons=trials)])
    ink=save(out/f"{seed}-bend.json",dict(gene=gene,ink=pen["state"]))["ink"]
    job=dict(ink=ink,reader=memory["reader"],eyeBoard=escher.grow(memory["gene"]),
             mode="bend", frames=[c["pixels"] for c in cases])
    escher.say_back(job["eyeBoard"])
    results,=worker(board,[job])
    assert worker(board,[job])[0]==results
    return results


def evaluate(memory,cases,bend):
    frames = [r["pixels"] for r in cases]
    modes = ["raw","live","rule","cut","birth"]
    jobs = [dict(ink=memory["birth" if m=="birth" else "ink"],reader=memory["reader"],
                 mode=m,frames=frames) for m in modes]
    board = escher.grow(memory["gene"])
    results = dict(zip(modes,worker(board,jobs),strict=True))
    assert worker(board,[jobs[1]])[0] == results["live"]
    assert results["raw"]==results["cut"]
    results["bend"]=bend
    stats = {}
    for family_name in ("all","wide","tall","step"):
        for kind in ("clean","straight","other","corner","end"):
            ids = [i for i,r in enumerate(cases) if not r["bend_overlap"] and kind in (r["kind"],r["detail"]) and family_name in ("all",r["shape"])]
            stats[family_name+"-"+kind] = dict(n=len(ids),**{
                mode:[sum(output[i]["paper"]==cases[i]["frame"] for i in ids),
                      sum(output[i]["guess"]==cases[i]["label"] for i in ids)]
                for mode,output in results.items()})
    return stats,results


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    memories = [grow(seed,out) for seed in SEEDS]
    cases=list(exam())  # All trials kept. Scores omit overlap across both schools.
    seen={v for f,_ in school() for kind,_,d in edits(f) if kind!="other" for v in orbit(d)}
    extra={v for f,_ in school() for _,_,d in edits(f) for v in orbit(d)}
    for c in cases:
        assert tuple(c["pixels"]) not in seen
        c["detail"]=c["kind"]
        if c["kind"]=="other":
            i=c["gap"]
            degree=sum(v for j,v in enumerate(c["pixels"]) if abs(i%5-j%5)+abs(i//5-j//5)==1)
            c["detail"]="corner" if degree==2 else "end"
        c["bend_overlap"]=tuple(c["pixels"]) in extra
    save(out/"cases.json",cases)
    known = {view for f,_ in school() for view in orbit(f)}
    assert not any(tuple(c["frame"]) in known for c in cases)
    print("practice patches",len(lessons(school())),"exam",len(cases),flush=True)
    scores={}
    for seed,mem in zip(SEEDS,memories):
        bend=extension(seed,mem,cases,out)
        stats,trace=evaluate(mem,cases,bend)
        scores[seed]=stats
        save(out/f"{seed}-results.json",trace)
        print(seed,{k:v for k,v in stats.items() if k.startswith("all")},flush=True)
    save(out/"scores.json",scores)
