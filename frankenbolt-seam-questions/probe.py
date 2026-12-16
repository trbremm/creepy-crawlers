"""Offline question selector. Run with python -m frankenbolt-seam-questions.probe."""
import json

import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pandora.aster_survival import FILES, ROOT, aster, load, mendel, save

folder = Path(__file__).parent
source = folder.parent/'frankenbolt-aster-survival'
board = mendel.grow(load(source/"genome.json"))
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
        const {key:k,face,read,target}=r.replay;
        const full=face.map((v,j)=>read[j]*dot(v,k));
        const bands=[1,3].map(d=>direction[d]*k[d]+direction[d+1]*k[d+1]);
        const parts=amp.map((v,j)=>bands.map(x=>v*read[j]*x));
        // Select before accessing target. The asker is the seam with the
        // largest impact of this trace on the full forecast.
        const effect=amp.map((v,j)=>v*projection*read[j]);
        const argmax=(list,score)=>list.reduce((a,b)=>score(b)>score(a)?b:a);
        const ask=argmax(effect.map((_,j)=>j),j=>Math.abs(effect[j]));
        const [u,v]=board.bonds[ask];
        const peers=board.bonds.flatMap(([a,b],j)=>j!==ask&&
          (a===u||b===u||a===v||b===v)?[j]:[]);
        if(!peers.length)throw Error('no peer');
        const strongest=argmax(peers,j=>Math.abs(effect[j]));
        const peak=argmax([0,1],h=>Math.abs(parts[ask][h]));
        // Ask through the other harmonic. Prefer a neighbour where that
        // component crosses the baseline or nearly cancels the forecast.
        const challenge=(j,h)=>Math.abs(parts[j][h])-Math.abs(full[j]);
        const other=1-peak;
        const peer=argmax(peers,j=>challenge(j,other));
        const selections={other:[peer,other],same:[argmax(peers,j=>challenge(j,peak)),peak],
          strongest:[strongest,peak],first:[argmax(peers,j=>challenge(j,0)),0],
          second:[argmax(peers,j=>challenge(j,1)),1]};
        function judge(j,h){
          const y=target[j],f=full[j],omit=f-parts[j][h];
          const benefit=(y-omit)**2-(y-f)**2;
          const sign=v=>Math.abs(v)<1e-10?0:Math.sign(v);
          const flip=Math.abs(y)>1e-10&&sign(f)*sign(omit)<0;
          return {j,h:h+1,y,f,omit,benefit,flip:Number(flip),
            fixes:Number(flip&&sign(y)===sign(omit))};
        }
        const res=Object.fromEntries(Object.entries(selections).map(([name,[j,h]])=>[name,judge(j,h)]));
        const all=peers.flatMap(j=>[judge(j,0),judge(j,1)]);
        const avg=field=>all.reduce((s,q)=>s+q[field],0)/all.length;
        res.random={flip:avg('flip'),fixes:avg('fixes'),benefit:avg('benefit')};
        const one=judge(ask,0),two=judge(ask,1);
        events.push({seed,start,end:rows.length,ask,one,two,res});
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
    rows = list(pool.map(visit,load(source/"trials.json")["survival"]))



events = [e for group in rows for e in group]
opposed = [e for e in events if min(abs(e[k]["benefit"]) for k in ("one","two"))>1e-10
           and e["one"]["benefit"]*e["two"]["benefit"]<0]
example = max(opposed,key=lambda e:min(abs(e[k]["benefit"]) for k in ("one","two")))
summary = {}
for k in events[0]["res"]:
    scores = [e["res"][k] for e in events]
    summary[k] = {field:sum(q[field] for q in scores) for field in ("flip","fixes","benefit")}
save(folder/"results.json",dict(events=len(events),opposed=len(opposed),summary=summary,example=example))
print(len(events),len(opposed),summary,example)
