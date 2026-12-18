"""Offline relative recall school, external examiner and query port."""
import json
from pathlib import Path
import random
import subprocess

from .seam_school import ROOT, dna
from .contact_lab import SEEDS
from .seam_port import edit_stream

LAB = ROOT/"ouroboros/rail"


def worker(gene, **kwargs):
    board = dna.grow(gene)
    if "saved" in kwargs:
        state = kwargs["saved"]
        if dna.grow(state["gene"]) != board:
            raise ValueError("foreign founder")
        kwargs["saved"] = dict(state, gene=board["gene"])
    js = "pandora/selective.mjs"
    modules = [js,"volumes/selective.mjs","volumes/return_seams.mjs","volumes/voice.mjs"]
    command = ["node","--permission",*["--allow-fs-read="+m for m in modules],js]
    packet = json.dumps(dict(board=board,**kwargs),allow_nan=False).encode()
    return json.loads(subprocess.check_output(command,input=packet,cwd=ROOT,timeout=180))


def history(rng, length, repeated=False):
    bits = [rng.randrange(2),rng.randrange(2)]
    initial = "".join(map(str,bits))
    answers, edits = [], []
    for i in range(length):
        side, value = rng.randrange(2), rng.randrange(2)
        if repeated and i in (0,1,2):
            side, value = 0, bits[0]
        answers.append([*bits,side])
        bits[side]=value
        edits.append("EW"[side]+str(value))
    stream = edit_stream(initial,edits)
    stream[0] *= 2
    return stream, answers[::-1]


def cue(rng, back, reverse):
    one,two = "BA" if reverse else "AB"
    out = ""
    while back:
        step = rng.choice((1,2)) if back>1 else 1
        out += one if step==1 else two
        back -= step
    return out


def train(seed, reverse):
    rng = random.Random(seed+31900)
    lessons = []
    for n in range(1,7):
        for _ in range(48):
            stream, answers = history(rng,n)
            questions = [dict(cue=cue(rng,i,reverse),label=a) for i,a in enumerate(answers)]
            lessons.append(dict(stream=stream,questions=questions))
    prev = json.loads((LAB.parent/"reread"/f"{seed}-learned.json").read_bytes())
    return worker(dna.selective(seed),lessons=lessons,protect=prev["protect"])


def exam(state, reverse, lengths=(7,8,9,17,32,63)):
    gene = state["gene"]
    rng = random.Random(gene["seed"]+93100)
    trials, labels = [], []
    for n in lengths:
        for i in range(6):
            stream, answers = history(rng,n+1,i==0)
            order = list(range(n))
            rng.shuffle(order)
            trials.append(dict(stream=stream[:-1],extra=stream[-1],
                               cues=[cue(rng,j,reverse) for j in order],
                               shifted=[cue(rng,j+1,reverse) for j in order]))
            labels.append([answers[j+1] for j in order])
    result = worker(gene,saved=state,trials=trials)
    report = []
    for trial, targets, row in zip(trials,labels,result,strict=True):
        counts = {k:sum(a==b for a,b in zip(row[k],targets,strict=True))
                  for k in ("answers","after","untouched","resumed","cut","swapped","disconnected")}
        counts["joint"] = sum(all(row[k][j]==y for k in ("answers","after","untouched","resumed"))
                              for j,y in enumerate(targets)) if row["intact"] else 0
        report.append(dict(depth=len(targets),tiles=row["tiles"],intact=row["intact"],**counts))
    return report


def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    records = {}
    for seed in SEEDS:
        for reverse in (False,True):
            arm = f"{seed}-"+("BA" if reverse else "AB")
            model = train(seed,reverse)
            state = model["saved"]
            report = exam(state,reverse)
            records[arm] = dict(fit=model["fit"],trials=report)
            print(arm,state["reader"]["hop"],sum(r["joint"] for r in report),
                  sum(r["depth"] for r in report),flush=True)
            with (folder/f"{arm}.json").open("x") as f:
                json.dump(state,f,indent=2)
    with (folder/"scores.json").open("x") as f:
        json.dump(records,f,indent=2)


if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]))

def query(args):
    if args.gaps or args.hold or args.wait or args.returns!=2 or args.donor or args.bank:
        raise ValueError("use --cue to request each strip answer")
    if args.reader not in ("select","reverse","meaning","opposite") and not args.state:
        raise ValueError("choose a strip reader or its saved state")
    name = f"{args.seed}-"+("BA" if args.reader=="reverse" else "AB")
    if args.initial and not args.edits or args.stream and args.edits:
        raise ValueError("use --initial with --edits, or supply a raw stream")
    if args.state and (args.edits or args.stream) or args.append and not args.state:
        raise ValueError("resume a saved memory with --append")
    path=LAB/f"{name}.json"
    if args.reader in ("meaning","opposite"):
        dialect="reverse" if args.reader=="opposite" else "ordinary"
        path=LAB.parent/"meaning"/f"{args.seed}-{dialect}.json"
    state = json.loads((args.state or path).read_bytes())
    if "strip" not in state["gene"]:
        raise ValueError("a selective checkpoint is required")
    stream = edit_stream(args.initial or "00", args.edits) if args.edits else args.stream
    if stream:
        if not 0<=stream[0]<=3:
            raise ValueError("initial pair must be from 0 to 3")
        stream[0] *= 2
    if not args.state and not stream:
        raise ValueError("start a strip with observations")
    if "association" in state["gene"] and (not args.cue or
            any(c not in state["gene"]["association"]["cues"] for c in args.cue)):
        raise ValueError("specify one or more cues K, M, P or R")
    cues = ["" if c=="NOW" else c for c in args.cue or ["NOW"]]
    result = worker(state["gene"],saved=state,episode=dict(
        stream=stream or args.append or [],cues=cues,cut=args.cut))
    if args.out:
        with args.out.open("x") as f:
            json.dump(result["saved"],f)
    print(json.dumps(result["answers"]))
