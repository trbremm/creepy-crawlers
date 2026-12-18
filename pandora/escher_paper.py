"""Run from the root with python -m pandora.escher_paper OUT."""
import json
import random
import subprocess
import sys
from pathlib import Path
from mendel import escher, cajal
from .escher_vision import session, WORKER, ROOT, SEEDS, node_env

# Supervised demonstrations only. No shape or length goes to the test worker.
DEMO = {"square":"RRRDDDLLLUUU", "stairs":"RDRDRD", "cup":"DDDRRRUUU",
        "coil":"RRRDDDLLLUURRD"}
CELLS = [5*y+x for y in range(4) for x in range(4)]


def teach(cue, path):
    blank = [0]*25
    tip = 0
    lessons = []
    for move in path+".":
        eye = [v*.4 for v in blank]
        eye[tip] = eye[20+cue] = 1
        lessons.append([eye, ".RDLU".index(move)])
        if move != ".":
            blank[tip] = 1
            tip += dict(R=1,D=5,L=-1,U=-5)[move]
            assert tip in CELLS
            blank[tip] = 1
    return lessons, blank


def perform(board, jobs):
    escher.say_back(board)
    files = ["pandora/escher_paper.mjs","volumes/escher.mjs","volumes/voice.mjs"]
    script = WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd = ["node","--permission",*["--allow-fs-read="+f for f in files],
           "--input-type=module","-e",script]
    result = json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
                        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not result["attempts"]
    return result["results"]


def run(seed, out, rounds=100):
    gene = escher.retina(seed)
    board = escher.grow(gene)
    examples, templates = zip(*(teach(i,p) for i,p in enumerate(DEMO.values())))
    rng = random.Random(seed)
    def repeat(rows):
        return [r for _ in range(rounds) for r in rng.sample(rows,len(rows))]
    school = repeat(sum(examples,[]))
    sight = repeat([[p,i+1] for i,p in enumerate(templates)]+[[[0]*25,0]])
    pen, birth, eye = session(board,[dict(lessons=school),dict(lessons=school,freeze=True),
                                     dict(lessons=sight)])
    def store(name, data):
        file = out/(str(seed)+"-"+name+".json")
        file.write_text(json.dumps(data,separators=(",",":"))+"\n", encoding="utf8", newline="\n")
        return json.loads(file.read_text(encoding="utf8"))
    memory = store("memory", dict(gene=gene,pen=pen["state"],eye=eye["state"]))
    board = escher.grow(memory["gene"])
    modes = dict(live={},dry={"dry":True},silent={"silent":True},split={"split":True},
                 motor={"muteMotor":True},birth={},pale={})
    jobs = [dict(saved=birth["state"] if mode=="birth" else memory["pen"],cue=i,cut=cut,
                 shade=.32 if mode=="pale" else .4)
            for mode,cut in modes.items() for i in range(4)]
    results = perform(board,jobs)
    assert results[:4] == perform(board,jobs[:4])
    scores = {}
    for j,mode in enumerate(modes):
        group = results[4*j:4*j+4]
        scores[mode] = [row["end"]=="stop" and row["paper"]==templates[i] and
                        [t["action"] for t in row["trace"]]==[v for _,v in examples[i]]
                        for i,row in enumerate(group)]
    store("paper",dict(zip(modes,[results[i:i+4] for i in range(0,len(results),4)])))
    print(seed, {k:sum(v) for k,v in scores.items()}, ["".join(".RDLU"[t["action"]] for t in row["trace"]) for row in results[:4]],flush=True)
    # Reopen the persisted ink record. Nothing else from a drawing
    # (including the command and motor history) enters the reader.
    sheets = json.loads((out/f"{seed}-paper.json").read_text())["live"]
    probes, labels = [], []
    for label,row in enumerate(sheets,1):
        for cell in [None]+CELLS:
            pixels = row["paper"].copy()
            if cell is not None:
                pixels[cell] ^= 1
            probes.append(pixels)
            labels.append((label,cell))
    reader, cut = session(board,[dict(saved=memory["eye"],probes=probes,cut=c)
                                  for c in ({},{"split":True})])
    assert reader["state"] == cut["state"] == memory["eye"]
    trials = []
    for (label,cell), pixels, guess, split in zip(labels, probes, reader["tests"], cut["tests"],strict=True):
        distances = [sum(x!=y for x,y in zip(pixels,t)) for t in [[0]*25,*templates]]
        nearest = [i for i,d in enumerate(distances) if d==min(distances)]
        trials.append(dict(label=label,cell=cell,pixels=pixels,guess=guess,split=split,
                           nearest=nearest[0] if len(nearest)==1 else None))
    store("vision",trials)
    for name in ("guess","nearest","split"):
        scores["reader_"+name] = [sum(t[name]==t["label"] for t in trials if (t["cell"] is None)==clean)
                        for clean in (True,False)]
    print("clean / flipped", {k:scores["reader_"+k] for k in ("guess","nearest","split")})
    return scores


if __name__=="__main__":
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    scores = {seed:run(seed,folder) for seed in SEEDS}
    (folder/"scores.json").write_text(json.dumps(scores,indent=2)+"\n",encoding="utf8",newline="\n")
