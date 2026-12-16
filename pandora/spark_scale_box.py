"""Offline next-change audit. Return aggregates without persisting samples."""
import sys
import json
import subprocess
from pathlib import Path
from .spark_scale import gene, ROOT, core_command


def audit(window):
    frames=[r["sample"] for r in map(json.loads,window.read_text().splitlines()) if r["event"]=="frame"][:500]
    genes=[gene.grow(gene.write(d))["delay"] for d in gene.DEPTHS]
    cmd=core_command("spark_scale")
    cmd[-1]=cmd[-1].split("for await(const line")[0]+"""
import {lattice} from './volumes/spark_scale.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {frames,genes}=JSON.parse(line);
  const history=frames.map(()=>[]);
  const scores=genes.map(g=>{
    const b=lattice(g),sum=Array(g.width).fill(0),count=sum.slice();
    let prev=null,pred=null;
    const all=[0,0,0],z=[0,0,0];
    for(const [k,p] of frames.entries()){
      const raw=[];
      for(const [name,scales] of g.ports){
        const values=name==='light'?[p.light]:p.ports[name];
        scales.forEach((v,i)=>raw.push(values?values[i]/v:null));
      }
      if(prev)raw.forEach((v,i)=>{
        if(v===null||prev[i]===null)return;
        for(const sign of [0,1]){
          const j=2*i+sign,u=(v-prev[i])*(sign?-1:1);
          const target=u>g.threshold?Math.min(1,u):0;
          if(k>=frames.length/2&&count[j]){
            for(const stats of j===6?[all,z]:[all]){
              stats[0]+=(target-pred[j])**2;
              stats[1]+=(target-sum[j]/count[j])**2;
              stats[2]++;
            }
          }
          sum[j]+=target;count[j]++;
        }
      });
      pred=b.sense(p);
      history[k].push(pred);
      prev=raw;
    }
    const report=([a,b,n])=>({mse:a/n,meanMse:b/n,n});
    return {depth:g.depth,all:report(all),positiveZ:report(z)};
  });
  if(attempts)throw Error('Network attempt');
  // Diagnostic forecast combination only. Never sent to a robot or field.
  function mixture(size){
    const g=genes[0],sum=Array(g.width).fill(0),count=sum.slice();
    const loss=sum.map(()=>Array(size).fill(0));
    let prev=null,n=0,total=0;
    for(const [k,p] of frames.entries()){
      const raw=[];
      for(const [name,scales] of g.ports){
        const values=name==='light'?[p.light]:p.ports[name];
        scales.forEach((v,i)=>raw.push(values?values[i]/v:null));
      }
      if(prev)raw.forEach((v,i)=>{
        if(v===null||prev[i]===null)return;
        for(const sign of [0,1]){
          const j=2*i+sign,u=(v-prev[i])*(sign?-1:1);
          const target=u>g.threshold?Math.min(1,u):0;
          if(count[j]){
            const a=[sum[j]/count[j],...history[k-1].map(x=>x[j])].slice(0,size);
            const w=loss[j].map(e=>Math.exp(-4*e));
            const estimate=a.reduce((s,x,i)=>s+x*w[i],0)/w.reduce((a,b)=>a+b);
            if(k>=frames.length/2){total+=(target-estimate)**2;n++;}
            a.forEach((x,i)=>loss[j][i]=.98*loss[j][i]+(target-x)**2);
          }
          sum[j]+=target;count[j]++;
        }
      });
      prev=raw;
    }
    return {mse:total/n,n};
  }
  console.log(JSON.stringify({scores,short:mixture(2),all:mixture(5)}));
}
"""
    raw=json.dumps(dict(frames=frames,genes=genes),allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=raw))


if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
