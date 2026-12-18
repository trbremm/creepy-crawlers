"""Audit only the live capacity supplier, offline, using #272 and the frozen trace."""
from io import BytesIO
import json
import subprocess

import torch
from .early_rings import ROOT, founder, drive, snapshot


def run(seed, pairs):
    host = founder(seed, 2)
    slots = []
    for pair in pairs:
        drive(host, [pair, None], 96, alternate=True)
        slots.append([int(n)+1 for n in host.count])
    buf = BytesIO()
    snapshot(host, buf, 0)
    buf.seek(0)
    twin = founder(seed, 2)
    twin.resume(buf)
    assert drive(host, [None, None], 672) == drive(twin, [None, None], 672)
    assert torch.equal(host.bend,twin.bend)
    after = [int(n)+1 for n in host.count]
    arms = {"full": [len(pairs)]*len(pairs), "one": [1]*len(pairs),
            "live": [row[0] for row in slots], "cut": [row[1] for row in slots]}
    datasets = {}
    for name,budget in arms.items():
        stored = []
        for n,pair in zip(budget,pairs):
            stored = (stored + [pair])[:n]
        datasets[name]=stored
    datasets["after_rest"]=datasets["live"][:after[0]]
    script = """
        const D=require('./docs/recursive-hive/discover.js');
        const arms=JSON.parse(require('fs').readFileSync(0,'utf8'));
        console.log(JSON.stringify(Object.fromEntries(Object.entries(arms).map(([k,p])=>{
          const r=D.infer(p);
          return [k,{seen:p.length,count:r.count,status:r.status}];
        }))));
    """
    result = json.loads(subprocess.check_output(["node","-e",script],text=True,
        cwd=ROOT,input=json.dumps(datasets)))
    return dict(seed=seed,slots=slots,after=after,restart=True,conditions=result)


if __name__=="__main__":
    torch.set_num_threads(1)
    source=ROOT/"oppenheimer/results/garden/discovery.json"
    pairs=json.loads(source.read_text(encoding="utf-8-sig"))["main"]["history"][-1]["pairs"]
    print(json.dumps([run(seed,pairs) for seed in range(4050,4053)],indent=2))
