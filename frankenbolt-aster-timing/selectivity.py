"""Post-hoc probe. Evaluate the same unit write everywhere, regardless of opening."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from pandora.aster_timing import aster, mendel, FILES, ROOT, save, load

folder = Path(__file__).parent
board = mendel.grow(load(folder/"genome.json"))
trials = load(folder/"trials.json")["adaptive"]
cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_timing.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
for await(const line of createInterface({input:process.stdin})){
  const {board,seed}=JSON.parse(line), rows=[];
  const result=trial(b=>{
    const brain=grow(b);
    return {sense(p){
      const r=brain.sense(p,{record:rows.length>=120});
      rows.push(r);
      return r;
    }};
  },board,seed,{},240);
  const events=[];
  for(let i=120;i<239;i++){
    const {timing,replay:{key,face,target}}=rows[i];
    const next=rows[i+1].replay;
    const gain=board.aster.rate*dot(key,next.key)/dot(key,key);
    function loss(mult){
      return face.reduce((s,w,j)=>{
        const shift=gain*mult*(target[j]-dot(w,key));
        return s+(next.target[j]-next.read[j]*(dot(w,next.key)+shift))**2;
      },0)/face.length;
    }
    const a=loss(0),b=loss(1);
    if(Math.abs(a-rows[i+1].timing.omitted)>1e-10||
       Math.abs(loss(timing.gain)-rows[i+1].timing.actual)>1e-10)throw Error('wrong probe');
    events.push({tick:i,benefit:a-b,adaptive:timing.gain,
                 original:1+board.timing.depth*Math.cos(timing.delta)});
  }
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,events}));
}"""


def visit(row):
    data = json.dumps(dict(board=board,seed=row["seed"]))
    run = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert all(row[k]==v for k,v in run["result"].items())
    return run["events"]


with ThreadPoolExecutor(max_workers=4) as pool:
    records = list(pool.map(visit,trials))
save(folder/"selectivity.json",records)
for key in ("adaptive","original"):
    gaps = []
    for events in records:
        good = [e[key] for e in events if e["benefit"]>1e-12]
        bad = [e[key] for e in events if e["benefit"]< -1e-12]
        gaps.append(mean(good)-mean(bad))
    print(key,"mean helpful minus harmful",mean(gaps),"positive lives",sum(v>0 for v in gaps))
    if key=="adaptive":
        learned = gaps
    else:
        print("more selective after deformation",sum(a>b for a,b in zip(learned,gaps)))
