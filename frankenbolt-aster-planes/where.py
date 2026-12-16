"""Post-hoc routing probe. The evaluator never feeds Aster an answer."""
from pathlib import Path
import json
import subprocess
from statistics import mean
from concurrent.futures import ThreadPoolExecutor
from pandora.aster_planes import ROOT, aster, mendel, FILES, load, save

folder = Path(__file__).parent
board = mendel.grow(load(folder/"genome.json"))
cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_planes.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
import {answer} from './volumes/aster_planes.mjs';
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
for await(const line of createInterface({input:process.stdin})){
  const {board,seed}=JSON.parse(line),frames=[],brain=grow(board);
  let roots;
  const result=trial(()=>({sense(p){
    const r=brain.sense(p,{record:true});
    frames.push(r.partition.observations);
    if(frames.length===90)roots=brain.save().trees;
    return r;
  }}),board,seed,{},180);
  const fit=frames.slice(0,90).flat(),choose=frames.slice(90,135).flat(),exam=frames.slice(135).flat();
  const probes=roots.flatMap((h,i)=>{
    if(!h.plane)return [];
    const peers=roots.flatMap((q,j)=>q.plane&&j!==i&&
      board.bonds[i].slice(0,2).some(k=>board.bonds[j].slice(0,2).includes(k))?[j]:[]);
    if(peers.length<2)return [];
    const pool=mean(fit.map(r=>r.credit[i]));
    const options=[-1,i,...peers].map(j=>{
      const side=r=>j<0?0:answer(roots[j].plane,r.x);
      const sums=[pool,pool],mass=[1,1];
      for(const r of fit){sums[side(r)]+=r.credit[i];mass[side(r)]++;}
      const loss=rows=>mean(rows.map(r=>(sums[side(r)]/mass[side(r)]-r.credit[i])**2));
      return {j,validation:loss(choose),test:loss(exam)};
    });
    const best=options.reduce((a,b)=>a.validation<=b.validation?a:b);
    return [{i,chosen:best.j,selected:best.test,own:options[1].test,
      pooled:options[0].test,neighbours:options.slice(2)}];
  });
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,probes}));
}"""


def visit(trial):
    msg = json.dumps(dict(board=board,seed=trial["seed"]))
    data = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))
    assert all(trial[k]==v for k,v in data["result"].items())
    return data["probes"]


with ThreadPoolExecutor(max_workers=4) as pool:
    rows = list(pool.map(visit,load(folder/"trials.json")["learn"]))
save(folder/"where.json",rows)
for k in ["pooled","selected","own"]:
    print(k,mean(mean(p[k] for p in world) for world in rows))
print("abstain, own, borrowed", [sum(probe(p) for world in rows for p in world) for probe in
      [lambda p:p["chosen"]<0,lambda p:p["chosen"]==p["i"],lambda p:p["chosen"] not in [-1,p["i"]]]])
print("wins",sum(p["selected"]<p["pooled"] for w in rows for p in w))
