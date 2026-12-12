"""Run python -B sphero/effort-eye.py. Replays matched live trips one decision at a time."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
import torch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "vision"))
import eye
from stack import Stack

if len(sys.argv)>1:
    lines = Path(sys.argv[1]).read_text(encoding="ascii").splitlines()
else:
    lines = subprocess.check_output(["node", root/"sphero/effort-traces.mjs"], text=True).splitlines()
rows = [json.loads(line) for line in lines]
rows.sort(key=lambda row: row["visit"])
arms = [a for row in rows for a in row["arms"]]
assert len(arms)==1728
assert all(a["arrived"] and not a["hits"] for a in arms)
assert all(abs(sum(a["watts"])*.02-a["drive"])<1e-6 for a in arms)

# Ring-wide flicker. Pre-roll at zero drive, then mask all padding.
lengths = torch.tensor([len(a["watts"]) for a in arms])
power = torch.zeros(len(arms)+2,int(lengths.max())+20)
for i,a in enumerate(arms):
    power[i,20:20+len(a["watts"])] = torch.tensor(a["watts"])
power[-2:] = torch.tensor([[.2],[1.]])
mask = torch.arange(power.shape[1]-20)[None,:]<lengths[:,None]
reference = (power[:-2].diff(dim=1)[:,19:]/2).clamp(-1,1)
x = (.2+power/8)[:,:,None,None].expand(-1,-1,6,1)
assert x.max()<1
with torch.no_grad():
    for seed in [2,3,4]:
        ring = Stack([eye.load(f"glam_s{seed}",seed)],6,1,jitter=False)
        out = torch.cat([ring.run(b)[:,:,0].mean(-1) for b in x.split(128)])[:,20:]
        response = out[:-2]
        corr = np.corrcoef(reference[mask],response[mask])[0,1]
        assert corr>.7 and out[-2:].abs().mean(1).max()<.05
        print(seed,"signed correlation",round(corr,3),"steady mean abs",out[-2:].abs().mean(1).tolist())
        for a,z in zip(arms,(response.square()*mask).sum(1)):
            a[seed] = z.item()
for a,z in zip(arms,(reference.square()*mask).sum(1)):
    a["exact"] = z.item()

def replay(mode, rotate=False):
    cells = {}
    predictions = {}
    pending = {}
    probes = 0
    totals = np.zeros((3,4))
    curve = []
    bodies = []
    for row in rows:
        body,visit = row["body"],row["visit"]
        if body not in bodies:
            bodies.append(body)
        idx = bodies.index(body)
        owner = (idx-1)%3 if rotate and visit>12 else idx
        key = owner,row["heading"]
        pair = cells.setdefault(key,[None,None])
        first,second = row["arms"]
        assert first["prior"]==second["prior"]
        choice = int(first["prior"])
        if mode!="school":
            if visit==2:
                choice = int(pair[0] is not None)
            elif visit>2:
                diff = pair[0]-pair[1]
                if abs(diff)>(.1 if mode=="live" else .02):
                    choice = int(diff>0)
                if key in pending:
                    choice = 1-pending.pop(key)
                    probes += 1
                elif mode in ("live","regular") and visit in (9,17):
                    choice = 1-choice
                elif mode in ("energy","drive","strong","exact",2,3,4) and visit in (5,13):
                    choice = 1-choice
        a = row["arms"][choice]
        if mode in ("surge2","surge3","surge4","slope","bill"):
            sensor = {"slope":"exact","bill":"supply","surge2":2,"surge3":3,"surge4":4}[mode]
            signal,limit = a[sensor],.10 if mode=="bill" else .30
            expected = predictions.get((key,choice),signal)
            if abs(signal-expected)>limit*expected:
                pending[key] = choice
            predictions[key,choice] = expected+.4*(signal-expected)
        cost = a["supply"]
        if mode=="live":
            cost = .02*len(a["watts"])+.4*a["drive"]
        elif mode in (2,3,4,"exact"):
            cost += .25*a[mode]
        elif mode=="strong":
            cost += 2*a[3]
        elif mode=="drive":
            cost = a["drive"]
        old = pair[choice]
        pair[choice] = cost if old is None else old+.4*(cost-old)
        totals[idx] += [a["supply"],a["drive"],a["exact"],choice!=first["prior"]]
        if idx==2 and row["heading"]==11:
            assert len(curve)==visit-1
            curve.append(totals[:,0].copy())
    print(mode, "extra surprise probes",probes,"supply / drive / squared changes / overrides",totals.sum(0).round(2),
          "supply per body",totals[:,0].round(2))
    return np.array(curve)

baseline = replay("school")
for mode in ("live","regular","energy","exact",2,3,4,"strong","settle","drive"):
    saved = (baseline-replay(mode)).sum(1)
    print("Cumulative supply joules saved, visits 1-24",saved.round(1))

for rotate in (False,True):
    print("Body change after visit 12",rotate)
    for mode in ("settle","regular","energy","surge2","surge3","surge4","slope","bill"):
        replay(mode,rotate)
