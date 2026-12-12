import {compareStrip} from './mood-strip.js';

// Adjoint of the ear's weighted divisor sum. Level d reads every d-th
// previous probe. The temporal unit is a probe, not a simulator tick.
export function memoryLevels(rows){
  return rows.map((_,k)=>{
    const d=k+1,values=rows[0].map(()=>0);
    let mass=0;
    for(let n=d;n<=rows.length;n+=d){
      mass+=d/n;
      rows[n-1].forEach((v,j)=>values[j]+=v*d/n);
    }
    return {d,values,mass};
  });
}

export function lagWeights(n,kind){
  const levels=memoryLevels(Array.from({length:n},(_,i)=>
    Array.from({length:n},(_,j)=>Number(i===j))));
  const used=kind==='zeta'?levels:levels.slice(0,1);
  const mass=used.reduce((s,l)=>s+l.mass/l.d,0);
  return levels.map((_,i)=>used.reduce((s,l)=>s+l.values[i]/l.d,0)/mass);
}
const tables=Object.fromEntries(['zeta','harmonic'].map(kind=>
  [kind,Array.from({length:8},(_,i)=>lagWeights(i+1,kind))]));

// Overlapping spans 1, 2, 4 and 8. Three adjacent averaging stages give
// Pascal weights. "recent" is a matched-width ablation of this history.
export function pool(rows,kind='pascal'){
  if(typeof kind==='function')return kind(rows);
  if(kind==='zeta'||kind==='harmonic'){
    const w=tables[kind][Math.min(8,rows.length)-1];
    return rows[0].map((_,j)=>w.reduce((s,v,i)=>s+v*rows[i][j],0));
  }
  const weights=kind==='recent'?[1,0,0,0]:kind==='equal'?[.25,.25,.25,.25]:[.125,.375,.375,.125];
  const y=rows[0].map(()=>0);
  weights.forEach((weight,k)=>{
    const span=Math.min(rows.length,2**k);
    for(let i=0;i<span;i++)for(let j=0;j<y.length;j++)
      y[j]+=weight*rows[i][j]/span;
  });
  return y;
}

export function scratch(map,kind){
  const probes=[],addresses=[];
  let travel=0;
  const arc=map.map(s=>travel+=s.step);
  travel=0;
  const level=map.reduce((a,s)=>a+s.lux,0)/map.length;
  const variation=map.slice(1).reduce((a,s,i)=>a+Math.abs(s.lux-map[i].lux),0)/(map.length-1);
  function sense(walk){
    travel+=walk.at(-1).step;
    const mean=walk.reduce((a,w)=>a+w.lux,0)/walk.length;
    const dev=walk.reduce((a,w)=>a+Math.abs(w.lux-mean),0)/walk.length;
    const change=walk.slice(1).reduce((a,w,i)=>a+Math.abs(w.lux-walk[i].lux),0)/(walk.length-1);
    const history=probes.length?pool(probes.map(p=>[p.raw,p.found,p.shift,p.conf]),kind):[0,0,0,0];
    return [mean/300,dev/30,change/10,(mean-level)/100,variation/10,
      probes.length?travel-probes[0].travel:1,...history];
  }
  function inspect(walk,index,raw,conf,survey=map){
    const shift=compareStrip(survey,survey===map?index:survey.length-1,walk);
    const origin=arc[index]-travel;
    const history=addresses.length?pool(addresses.map(p=>{
      const delta=origin-p.origin;
      return [Math.abs(delta),Math.abs(delta)/(travel-p.travel+.01),delta];
    }),kind):[0,0,0];
    // Phase difference between displacement on the remembered trail and
    // displacement since each probe. Keep the two wavelengths separate.
    const phases=[];
    for(const period of [1.6,4,arc.at(-1)]){
      for(const depth of [4,16,48]){
        const n=Math.min(addresses.length,kind==='recent'?1:depth);
        let c=0,s=0;
        for(let i=0;i<n;i++){
          const gap=origin-addresses[i].origin;
          if(!arc.at(-1))continue;
          const angle=(gap-Math.round(gap/arc.at(-1))*arc.at(-1))*2*Math.PI/period;
          c+=Math.cos(angle)/n;
          s+=Math.sin(angle)/n;
        }
        phases.push(c,s);
      }
    }
    return {origin,offset:shift.offset,x:[...shift.x,+raw,conf,...history,+!!addresses.length,...phases]};
  }
  function remember(candidate,raw,conf){
    probes.unshift({raw:+raw,found:+!!candidate,shift:Math.abs(candidate?.offset??0)/100,conf,travel});
    if(probes.length>8)probes.pop();
    if(candidate){
      addresses.unshift({origin:candidate.origin,travel});
      if(addresses.length>48)addresses.pop();
    }
  }
  return {sense,inspect,remember};
}
