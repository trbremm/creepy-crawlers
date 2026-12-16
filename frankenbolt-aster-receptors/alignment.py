"""Post-hoc mixed-receptor probe. Replay the adaptive histories, never drive T1."""
import json
import subprocess
from pathlib import Path
from statistics import mean
from concurrent.futures import ThreadPoolExecutor
from pandora.aster_receptors import ROOT, aster, mendel, FILES, load, save

folder = Path(__file__).parent
board = mendel.grow(load(folder/"genome.json"))
cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_receptors.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
import {senseField} from './volumes/aster_receptors.mjs';
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
for await(const line of createInterface({input:process.stdin})){
  const {board,seed}=JSON.parse(line),frames=[],brain=grow(board);
  let snapshot;
  const result=trial(()=>({sense(p){
    const r=brain.sense(p,{record:frames.length>=90});
    frames.push(r.growth.observations);
    if(frames.length===90)snapshot=brain.save().receptors;
    return r;
  }}),board,seed,{},180);
  const rows=frames.slice(90);
  const mixed=snapshot.flatMap(([site],i)=>{
    if(site.organ?.k!==3)return [];
    const loss=(shift,zero=false)=>mean(rows.map((frame,t)=>{
      const {fields,y}=frame[i];
      const input=fields.slice();
      const mixed=fields[3].slice();
      const source=rows[(t+shift)%rows.length][i].fields[3];
      for(let j=4;j<12;j++)mixed[j]=zero?0:source[j];
      input[3]=mixed;
      const prediction=senseField(site,input).outputs.at(-1);
      return (prediction-y[0])**2;
    }));
    return [{i,actual:loss(0),zero:loss(0,true),
      shifted:mean([1,7,23,45,67,83,89].map(k=>loss(k)))}];
  });
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,mixed}));
}"""


def visit(trial):
    msg = json.dumps(dict(board=board,seed=trial["seed"]))
    data = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))
    assert all(trial[k]==v for k,v in data["result"].items())
    return data["mixed"]


with ThreadPoolExecutor(max_workers=4) as pool:
    worlds = list(pool.map(visit,load(folder/"trials.json")["adaptive"]))
held = load(folder/"held.json")
for rows,refs in zip(worlds,held,strict=True):
    for row in rows:
        assert abs(row["actual"]-refs[0]["results"][row["i"]]["errors"]["expressed"])<1e-10
save(folder/"alignment.json",worlds)
mixed = [r for w in worlds for r in w]
print("sites per world",list(map(len,worlds)))
for key in ["actual","zero","shifted"]:
    print(key,mean(r[key] for r in mixed),sum(r["actual"]<r[key] for r in mixed))
    print("worlds better",sum(mean(r["actual"] for r in w)<mean(r[key] for r in w)
                              for w in worlds if w))
print(max(((i,r) for i,w in enumerate(worlds,1701) for r in w),key=lambda p:p[1]["shifted"]-p[1]["actual"]))
