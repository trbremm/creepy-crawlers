"""Two questions on the same returning trace. Post-hoc, outside the brain."""
import json

import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pandora.aster_survival import FILES, ROOT, aster, load, mendel, save

folder = Path(__file__).parent
board = mendel.grow(load(folder/"genome.json"))
xyz = board["geometry"]["xyz"]
axes = [[(xyz[b][j]-xyz[a][j])/length for j in (0,1)] for a,b,length in board["bonds"]]
indices = [max(range(len(axes)),key=lambda i: abs(axes[i][j])) for j in (0,1)]
cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_survival.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
for await(const line of createInterface({input:process.stdin})){
  const {board,seed,indices}=JSON.parse(line), rows=[],events=[],active=[];
  const result=trial(b=>{
    const brain=grow(b);
    return {sense(p){
      const r=brain.sense(p,{record:true});
      const queue=r.wakes.slice();
      for(const h of active){
        const key=r.replay.key;
        const sim=dot(h.key,key)/dot(key,key);
        if(sim<board.resonance.depart)h.away=true;
        if(!h.away||sim<board.resonance.return_at)continue;
        h.done=true;
        const start=h.start,wake=queue.shift();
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
        if(Math.abs(strength-wake.strength)>1e-10)throw Error('wrong trace');
        const answers=indices.map(j=>{
          const actual=r.replay.target[j];
          const full=r.replay.read[j]*dot(r.replay.face[j],key);
          const omit=full-amp[j]*projection*r.replay.read[j];
          const benefit=(actual-omit)**2-(actual-full)**2;
          const sign=v=>Math.abs(v)<1e-10?0:Math.sign(v);
          const flip=[actual,full,omit].every(v=>sign(v))&&sign(full)!==sign(omit)?
            (sign(full)===sign(actual)?1:-1):0;
          return {actual,full,omit,benefit,flip};
        });
        events.push({seed,start,end:rows.length,answers,weight:wake.weight,credit:wake.credit});
      }
      if(queue.length)throw Error('unmatched');
      for(let j=active.length-1;j>=0;j--)if(active[j].done)active.splice(j,1);
      if(r.replay)active.push({key:r.replay.key,start:rows.length});
      rows.push({t:p.t,r});
      return r;
    }};
  },board,seed,{},240);
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,events}));
}"""


def visit(trial):
    msg = json.dumps(dict(board=board,indices=indices,seed=trial["seed"]))
    data = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))
    assert all(trial[k]==v for k,v in data["result"].items())
    return data["events"]


with ThreadPoolExecutor(max_workers=4) as pool:
    rows = list(pool.map(visit,load(folder/"trials.json")["survival"]))


def summarize(events):
    opposite = []
    flips = [0,0]
    split = []
    for e in events:
        a,b = e["answers"]
        if min(abs(a["benefit"]),abs(b["benefit"]))>1e-10 and a["benefit"]*b["benefit"]<0:
            opposite.append(e)
        if a["flip"]*b["flip"]<0:
            split.append(e)
        flips[0]+=int(bool(a["flip"]))
        flips[1]+=int(bool(b["flip"]))
    return dict(seed=events[0]["seed"],returns=len(events),opposite=len(opposite),flips=flips,
                split=len(split),example=max(split or opposite,
                key=lambda e:min(abs(x["benefit"]) for x in e["answers"]),default=None))


reports = [summarize(events) for events in rows]
save(folder/"questions.json",dict(indices=indices,axes=[axes[i] for i in indices],worlds=reports))
for k in ["returns","opposite","split"]:
    print(k,sum(r[k] for r in reports),sum(r[k]>0 for r in reports))
print(indices,[axes[i] for i in indices])
print(max((r["example"] for r in reports if r["split"]),key=lambda e:min(abs(x["benefit"])
      for x in e["answers"]),default=reports[0]["example"]))
