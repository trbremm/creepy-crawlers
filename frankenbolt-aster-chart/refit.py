"""Post-hoc frozen coordinates. Calibrate fresh identical readers on unseen packets."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from pandora.aster_chart import FILES, ROOT, aster, load, mendel, save

folder = Path(__file__).parent
board = mendel.grow(load(folder/"genome.json"))
cmd = aster.core_command("aster")
cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
prefix = cmd[-1].partition("for await(const line")[0]
cmd[-1] = prefix.replace("./volumes/aster.mjs","./volumes/aster_chart.mjs")+"""
import {trial} from './pandora/aster_twin.mjs';
import {project,birth} from './volumes/aster_chart.mjs';
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
for await(const line of createInterface({input:process.stdin})){
  const {board,seed}=JSON.parse(line),frames=[],brain=grow(board),g=board.chart;
  let sites;
  const result=trial(()=>({sense(p){
    const r=brain.sense(p,{record:frames.length>=90});
    frames.push(r.chart.observations);
    if(frames.length===90)sites=brain.save().charts;
    return r;
  }}),board,seed,{},180);
  const initial=birth(g),random=Array.from({length:7},(_,i)=>birth({...g,seed:g.seed+97*(i+1)}));
  const jobs=[0,1,2].map(j=>{
    const rows=sites.map((pair,i)=>{
      const fit=frames.slice(90,135).map(f=>f[i]).filter(o=>o.y.length>j);
      const test=frames.slice(135).map(f=>f[i]).filter(o=>o.y.length>j);
      if(!fit.length||!test.length)throw Error('missing events');
      const bias=mean(fit.map(o=>o.y[j]));
      // Center each channel on the calibration interval. Fit a four-weight
      // ridge reader with unit penalty by solving its normal equations.
      function loss(axes){
        const map=o=>project(pair[j],o.x,g,axes).coords;
        const x=fit.map(map),ids=[0,1,2,3],center=ids.map(k=>mean(x.map(v=>v[k])));
        const cols=ids.map(k=>x.map(v=>v[k]-center[k]));
        const y=fit.map(o=>o.y[j]-bias);
        const A=ids.map(k=>[...ids.map(l=>dot(cols[k],cols[l])+Number(k===l)),dot(cols[k],y)]);
        for(const k of ids){
          const diag=A[k][k];
          A[k]=A[k].map(v=>v/diag);
          for(const l of ids)if(l!==k)A[l]=A[l].map((v,m)=>v-A[k][m]*A[l][k]);
        }
        const w=A.map(row=>row[4]);
        return mean(test.map(o=>(o.y[j]-bias-dot(w,map(o).map((v,k)=>v-center[k])))**2));
      }
      return {mean:mean(test.map(o=>(o.y[j]-bias)**2)),own:loss(pair[j].axes),fixed:loss(initial),
        otherJob:loss(pair[j===0?1:0].axes),otherSite:loss(sites[(i+37)%sites.length][j].axes),
        random:mean(random.map(loss))};
    });
    return Object.fromEntries(Object.keys(rows[0]).map(k=>[k,mean(rows.map(r=>r[k]))]));
  });
  if(attempts)throw Error('network');
  console.log(JSON.stringify({result,jobs}));
}"""


def visit(trial):
    msg = json.dumps(dict(board=board,seed=trial["seed"]))
    data = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=msg.encode()))
    assert all(trial[k]==v for k,v in data["result"].items())
    return data["jobs"]


with ThreadPoolExecutor(max_workers=4) as pool:
    rows = list(pool.map(visit,load(folder/"trials.json")["plastic"]))
save(folder/"refit.json",rows)
for group in zip(*rows):
    print({k:(round(mean(r[k] for r in group),8),sum(r["own"]<r[k] for r in group)) for k in group[0]})
