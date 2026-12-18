"""Challenge the Genesis address interpretation without changing the learner."""
import json
import random
import subprocess
from mendel import genesis
from .lesson_growth import ROOT, SEEDS, run

WAVES = """
import {tissue} from './volumes/voice.mjs';
import {readFileSync} from 'node:fs';
const mesh=JSON.parse(readFileSync(0,'utf8'));
const face=Array.from({length:25},(_,i)=>100+i);
const rows=[];
for(const [name,base] of Object.entries(mesh))for(const tick of [4,5]){
  const v=tissue({...base,substeps:tick});
  const waves=face.slice(0,24).map(site=>v.pulse([site-100],[1],face));
  const active=waves.map(w=>face.filter((_,i)=>w[i]>0));
  const single=active.filter(a=>a.length===1);
  rows.push({name,tick,distinct:new Set(waves.map(w=>JSON.stringify(w))).size,
    uniqueSingle:new Set(single.flat()).size, silent:active.filter(a=>!a.length).length,
    ambiguous:active.filter(a=>a.length>1).length});
}
console.log(JSON.stringify(rows));
"""


def challenge(seed):
    # Replay the exact draw order of lesson_growth.trial, including unused shuffles.
    rng = random.Random(seed)
    ports = rng.sample(range(24), 24)
    hubs = rng.sample(range(50, 75), 4)
    links = [None]*24
    for i in range(4):
        rng.sample(range(6), 6)
        for p in ports[i*6:i*6+6]:
            links[p] = hubs[i]
    card = genesis.write(links)
    mesh = genesis.grow(card)
    if genesis.audit(card, mesh) != links:
        raise ValueError("Invalid contacts")
    waves = json.loads(subprocess.check_output(
        ["node", "--permission", "--allow-fs-read=volumes/voice.mjs",
         "--input-type=module", "-e", WAVES], input=json.dumps(mesh).encode(),
        cwd=ROOT, timeout=60))
    rotated = [ports[i//6*6+(i+3)%6] for i in range(24)]
    scenes = [dict(cue=p, start=0, direction=1) for p in ports]
    saved, scores = {}, []
    for phase, n in [("common", 0), ("conflict", 2), ("redundant", 1)]:
        answers = [(i//6 % 2) ^ int(i % 6 < n) for i in range(24)]
        rounds = []
        for _ in range(7):
            rounds.append(rng.sample(range(24), 24))
            for i in range(4):
                rng.sample(ports[i*6:i*6+6], 6)
        arms = dict(identity=(ports, ports), stable=(rotated, rotated),
                    examOnly=(ports, rotated))
        jobs = []
        for name, (train, test) in arms.items():
            practice = [[scenes[i], train[i], [1-answers[i], answers[i]]]
                        for order in rounds[:-1] for i in order]
            jobs.append(dict(arm="recruit", saved=saved.get(name), practice=practice,
                             exam=list(zip(scenes, test))))
        results = run(mesh, jobs)
        if results[0]["state"] != results[2]["state"]:
            raise ValueError("Exam intervention changed memory")
        for name, result in zip(arms, results):
            saved[name] = result["state"]
            scores.append(dict(phase=phase, mapping=name,
                               contacts=len(result["state"]["contacts"]),
                               correct=sum(p == 3*a for p, a in zip(result["picks"], answers))))
    return dict(seed=seed, waves=waves, scores=scores)


if __name__ == "__main__":
    print(json.dumps([challenge(s) for s in SEEDS], indent=2))
