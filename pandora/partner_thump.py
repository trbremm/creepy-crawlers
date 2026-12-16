"""Matched offline thump trials on both Atlas descendants."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

from mendel import partner_thump as genes
from .partner_atlas import replay, NAMES
from .seam_births import core_command
from .roam import ROOT, digest, save, load, rows

GOAL = "Add the thump ear too (but improve it)"
CORE = "partner_thump"
SEEDS = list(range(2401,2433))


def bench(g):
    cmd = ["node","--permission","--allow-fs-read=volumes","--allow-fs-read=docs/bolt",
           "--allow-fs-read=docs/frankenbolt","--allow-fs-read=pandora/partner_thump.mjs",
           "pandora/partner_thump.mjs"]
    data = json.dumps(dict(g=g,seeds=SEEDS)).encode()
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data))


def check(board, packets):
    live = replay(CORE, board, packets)
    cut = replay(CORE, board, packets, muteThump=True)
    split = replay(CORE, board, packets[:47])
    tail = replay(CORE, board, packets[47:], split["state"])
    if tail["state"] != live["state"] or split["rows"]+tail["rows"] != live["rows"]:
        raise ValueError("Restart drift")
    parent = genes.partner_atlas.grow(genes.partner_atlas.write("yang" if "aster" in board else "spark"))
    ref = replay("partner_atlas", parent, packets)
    cut["state"].pop("thump")
    for row in cut["rows"]:
        row.pop("thump")
    if cut != ref:
        raise ValueError("Ear bypass")
    hits = [i for i,r in enumerate(live["rows"]) if r["thump"]["hit"]]
    def different(a,b):
        return any(a[k]!=b[k] for k in ("speed","heading"))
    changed = [i for i,(a,b) in enumerate(zip(live["rows"],cut["rows"],strict=True)) if different(a,b)]
    silent = replay(CORE, board, packets[47:], split["state"], muteThump=True)
    isolated = [i for i,(a,b) in enumerate(zip(tail["rows"],silent["rows"],strict=True),47)
                if different(a,b)]
    if not isolated or isolated[0]<48:
        raise ValueError("Missing simultaneous knock effect")
    if 48 not in hits or not changed or changed[0]<hits[0]:
        raise ValueError("Missing sensory effect")
    return dict(hits=hits,knockChange=isolated[0],firstChange=changed[0],changed=len(changed),restart=digest(tail["state"]))


def study(request,folder,verify=False):
    if request!=GOAL:
        raise ValueError("Unexpected goal")
    root=Path(folder)
    if not verify:
        root.mkdir(parents=True)
    def record(name,value):
        path=root/(name+".json")
        if verify:
            if load(path)!=value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path,value)
    boards=[]
    for name in NAMES:
        card=genes.write(name)
        boards.append(genes.grow(card))
        record("yin" if name=="spark" else name,card)
    files=[s.split("=",1)[1] for s in core_command(CORE) if s.startswith("--allow-fs-read=")]
    files+=["pandora/partner_thump.py","pandora/partner_thump.mjs","mendel/partner_thump.py","pandora/rings.mjs"]
    record("request",dict(operation="pandora/partner_thump.py",request=request,body="Frankenbolt",
           seeds=SEEDS,hardware=False,boards=digest(boards),
           source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    experiment=bench(boards[0]["thump"])
    stats=experiment["stats"]
    if (stats["motor"][1]["total"] >= stats["motor"][0]["total"]
            or stats["across"][1]["at48"] <= stats["motor"][1]["at48"]):
        raise ValueError("No separation")
    frames=rows(ROOT/"frankenbolt-roam/odometry-check.jsonl")[2:]
    stationary=[]
    for offset in (0,.25):
        packets=[]
        for i,row in enumerate(frames):
            v=[row["raw"]["accelerometer"][k] for k in "xyz"]
            if i==13:
                v[2]+=offset
            packets.append(dict(t=row["host_t"]-frames[0]["host_t"],velocity=[0,0],light=0,
                                ports=dict(accelerometer=v,velocity=[0,0],applied_roll=[0,0])))
        stationary.append([i for i,r in enumerate(replay(CORE,boards[0],packets)["rows"]) if r["thump"]["hit"]])
    if stationary!=[[],[13]]:
        raise ValueError("Stationary regression "+str(stationary))
    with ThreadPoolExecutor(max_workers=2) as pool:
        yin,yang=pool.map(lambda b:check(b,experiment["packets"]),boards)
    result=dict(yin=yin,yang=yang,bench=stats,stationary=stationary,network_attempts=0,
                missing=["Physical transfer","Closed-loop moving trials","Independent replication"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(GOAL,folder,True)
