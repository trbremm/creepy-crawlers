"""Post-hoc read-only instrument for the change in forecast before observing velocity."""
import json
import math
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from pandora.aster_resonance import FILES, ROOT, aster, load, mendel, save

folder = Path(__file__).parent
board = mendel.grow(load(folder/"genome.json"))
cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_resonance.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
for await(const line of createInterface({input:process.stdin})){
  const {board,seed}=JSON.parse(line), rows=[],events=[];
  const result=trial(b=>{
    const brain=grow(b);
    return {sense(p){
      const r=brain.sense(p,{record:true});
      for(const wake of r.wakes){
        const start=rows.findIndex(o=>o.t===wake.born);
        const first=rows[start].r.replay;
        const direction=first.key.slice();
        const amp=first.target.map((y,i)=>y-dot(first.face[i],first.key));
        for(let i=start;i<rows.length;i++){
          const {replay:{key},timing}=rows[i].r;
          const eta=board.aster.rate*timing.gain/dot(key,key);
          if(i===start)amp.forEach((v,j)=>amp[j]*=eta);
          else{
            const projection=dot(direction,key);
            direction.forEach((v,j)=>direction[j]-=eta*projection*key[j]);
          }
        }
        // Current key and read sensitivity are known before the outcome.
        const projection=dot(direction,r.replay.key);
        const strength=Math.sqrt(amp.reduce((s,v,j)=>
          s+(v*projection*r.replay.read[j])**2,0)/amp.length);
        events.push([rows.length,wake.age,strength,Math.abs(wake.credit)]);
      }
      rows.push({t:p.t,r});
      return r;
    }};
  },board,seed,{},240);
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,events}));
}"""


def visit(trial):
    msg = json.dumps(dict(board=board,seed=trial["seed"]))
    data = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))
    assert all(trial[k]==v for k,v in data["result"].items())
    events = data["events"]
    train = [r for r in events if r[0]<120]
    test = [r for r in events if r[0]>=120]
    pool = mean(r[3] for r in train)

    def predict(row,k):
        weights = [math.exp(-.5*(math.log(max(row[k],1e-14)/max(r[k],1e-14))/.65)**2)
                   for r in train]
        return (3*pool+sum(w*r[3] for w,r in zip(weights,train)))/(3+sum(weights))
    scores = {name:mean((predict(r,k)-r[3])**2 for r in test)
              for k,name in enumerate(["age","strength"],1)}
    assert abs(scores["age"]-trial["age"]["learned"])<1e-10
    return dict(seed=trial["seed"],pool=trial["age"]["pooled"],**scores)


with ThreadPoolExecutor(max_workers=4) as pool:
    rows = list(pool.map(visit,load(folder/"trials.json")["resonant"]))
save(folder/"survival.json",rows)
for k in ["pool","age","strength"]:
    print(k,mean(r[k] for r in rows),sum(r["strength"]<r[k] for r in rows))
