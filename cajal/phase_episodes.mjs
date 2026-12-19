import {project} from '../docs/kraken/questions.mjs';
import {g,stream,regulator} from './phase_stream.mjs';
import {writeFileSync,mkdirSync} from 'node:fs';
const start=512,stop=2048,span=stop-start;
const sum=v=>v.reduce((a,b)=>a+b,0);
function trial(seed,change){
  const tape=stream(seed,0,change),signal=regulator(seed,false,change);
  const init=[0,1].map(k=>sum(signal.slice(0,start).map(x=>x[k]))/start);
  const window=signal.map((_,t)=>{
    if(t<start)return null;
    return [0,1].map(k=>{
      const x=signal.slice(t-47,t+1).map(s=>s[k]);
      const mean=sum(x)/48;
      const amplitude=[1,2,3].map(h=>{
        const angle=i=>2*Math.PI*h*i/48;
        return Math.hypot(sum(x.map((v,i)=>v*Math.cos(angle(i)))),sum(x.map((v,i)=>v*Math.sin(angle(i)))))/24;
      });
      return {mean,max:Math.max(...x),peak:mean+sum(amplitude)};
    });
  });
  const result={};
  function replay(mode,shift=0,hold=-1){
    const l={},loss=[0,0],base=[0,0],writes=[];
    let y=[0,0],setting=init,end=0,over=0;
    const rotated=new Set(result.episodes?.writes.map(t=>start+(t-start+shift)%span));
    tape.forEach(({x,target},t)=>{
      const error=target.map((v,k)=>v-y[k]);
      let tune=null;
      if(t>=start&&t<stop){
        const power=window[t].map(v=>v.mean);
        const ratio=a=>g.rate*sum(a.map((v,k)=>Math.max(0,v-.01)/setting[k]));
        const risk=ratio(window[t].map(v=>v.peak));
        if(t>=end+16&&(mode==='episodes'?risk>=1.6:mode==='mean'?ratio(power)>=1.6:mode==='max'?ratio(window[t].map(v=>v.max))>=1.6:false))end=t+8;
        if(t<end||mode==='continuous'||mode==='shift'&&rotated.has(t)){
          setting=power;if(hold>=0)setting[hold]=init[hold];writes.push(t);
        }
        // Diagnostic only. Credit sees the immediately preceding local frame.
        const actual=[0,0];
        for(const f of l.questions.frames)for(let k=0;k<f.length;k+=2)actual[+(f[k]>=4)]+=f[k+1]**2;
        if(mode==='local')setting=actual.map(v=>v+.01);
        if(ratio(actual.map(v=>v+.01))>2)over++;
        tune=setting;
      }
      if(t>=2112)for(let k=0;k<2;k++){
        loss[k]+=error[k]**2;base[k]+=target[k]**2;
      }
      y=project(l,g,x,error,{freeze:t>=stop},tune);
    });
    return {over,last:writes.at(-1),setting,count:writes.length,errors:loss.map((v,k)=>Math.sqrt(v/base[k])),
      ...(mode==='episodes'?{writes}:{})};
  }
  for(const name of ['episodes','fixed','continuous','mean','max','local'])result[name]=replay(name);
  result.rotations=[17,31,67,113,199,347,521,811].map(d=>replay('shift',d));
  if(change){
    result.holdSum=replay('shift',811,0);
    result.holdDifference=replay('shift',811,1);
  }
  return result;
}
const study={};
for(const change of [false,true,'sparse']){
  const rows=study[change==='sparse'?'sparse':change?'changing':'steady']=[7,19,53].map(s=>trial(s,change));
  for(const mode of Object.keys(rows[0])){
    const runs=rows.flatMap(row=>row[mode]);
    const avg=fn=>sum(runs.map(fn))/runs.length;
    console.log(change,mode,avg(r=>r.count),avg(r=>r.over),avg(r=>r.errors[0]),avg(r=>r.errors[1]));
  }
}
mkdirSync('kraken/results/interference-v1',{recursive:true});
writeFileSync('kraken/results/interference-v1/episodes.json',JSON.stringify(study,null,2)+'\n');
