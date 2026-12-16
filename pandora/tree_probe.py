"""Restore one dropped pulse at a time on the recorded plastic sensory stream."""
import gzip
import json
import subprocess
import torch
from .tree_t1 import ROOT, SEEDS, ForecastTree

REPLAY = """
import {create} from './volumes/extrapolator.mjs';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const {board,rows,pulses,restore}=JSON.parse(readFileSync(0,'utf8'));
const live=create(board), results=[];
for(const row of rows){
  const t=row.t;
  if(restore[t]){
    const fork=create(board,live.save());
    let peak=0,first=null;
    for(let i=t;i<t+board.tree.period;i++){
      const r=rows[i];
      const {request}=fork.sense(r.acceleration,false,i===t?restore[t]:null);
      fork.commit(r.delivered);
      const delta=Math.hypot(...request.map((v,j)=>v-r.request[j]));
      if(delta>1e-10 && first===null)first=i;
      peak=Math.max(peak,delta);
    }
    results.push({drop_tick:t-1,first,peak});
  }
  assert.deepEqual(live.sense(row.acceleration,false,pulses[t]).request,row.request);
  live.commit(row.delivered);
}
console.log(JSON.stringify(results));
"""

def probe(folder):
    board=json.loads((folder/"board.json").read_bytes())
    torch.set_num_threads(1)
    results={}
    for seed in SEEDS:
        with gzip.open(folder/f"{seed}-plastic.json.gz") as stream:
            data=json.load(stream)
        elastic=ForecastTree(board["tree"],False)
        pulses,restore={},{}
        for event in data["events"]:
            tick=event["t"]+1
            pulses[tick]=event["signal"]
            matched=elastic.step(event["forecast"])
            if not event["arrivals"]:
                assert matched["arrivals"]==[event["address"]]
                restore[tick]=matched["signal"]
        payload=dict(board=board,rows=data["rows"],pulses=pulses,restore=restore)
        results[seed]=json.loads(subprocess.check_output(
            ["node","--input-type=module","-e",REPLAY],cwd=ROOT,
            input=json.dumps(payload).encode()))
    return results

if __name__=="__main__":
    print(json.dumps(probe(ROOT/"frankenbolt-tree"),indent=2))
