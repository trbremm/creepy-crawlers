// Two signed contacts in the existing Voice mesh. No teacher in the exam.
import {tissue} from './voice.mjs';

export function artist(board,saved,cut={}){
  const {mesh,inputs,contacts,outputs,gene:g,artist:a}=board;
  const eye=tissue({...mesh,substeps:g.clock}), hand=tissue({...mesh,substeps:g.exit_ticks});
  let seed=g.seed;
  const init=()=>g.initial*((seed=(1664525*seed+1013904223)>>>0)/2147483648-1);
  const weights=saved?structuredClone(saved.weights):a.widths.map(()=>[[init(),init()],[init(),init()]]);
  if((saved&&saved.seed!==g.seed)||weights.length!==3||weights.some(w=>w.length!==2||
    w.some(r=>r.length!==2||r.some(v=>!Number.isFinite(v)||Math.abs(v)>2))))throw Error("bad contacts");
  const receive=x=>eye.pulse(inputs.slice(0,2),x,contacts.slice(0,2),cut)
      .map(v=>v/(mesh.damping*mesh.axial**4));
  function send(x,w){
    const j=w.map(([u,v])=>u*x[0]+v*x[1]);
    return hand.pulse(contacts.slice(0,2),cut.motor?[0,0]:j,outputs.slice(0,2))
      .map(v=>v/(mesh.damping*mesh.axial**2));
  }
  function learn({input,output,widths}){
    const i=a.widths.findIndex(([l,r])=>l===widths[0]&&r===widths[1]);
    if(i<0)throw Error("unwired scale");
    const x=receive(input), w=weights[i], seen=send(x,w);
    const energy=x[0]**2+x[1]**2;
    if(energy&&!cut.freeze)w.forEach((row,k)=>x.forEach((v,j)=>{
      row[j]+=a.gain*(output[k]-seen[k])*v/energy;
    }));
  }
  // Development supplies scale addresses. Interpolate trained synapses
  // on the balanced binary tree's [1/3,1/2] width fraction interval.
  const knots=a.widths.map(([l,r])=>l/(l+r));
  const taps=new Map();
  function pair(u,v,l=1,r=1){
    if(l>r){const [s,d]=pair(v,u,r,l);return [s,-d];}
    const t=l/(l+r);
    if(!(t>=1/3&&t<=.5))throw Error("outside growth range");
    if(!taps.has(t)){
      const factors=knots.map((x,i)=>knots.reduce((p,y,j)=>i===j?p:p*(t-y)/(x-y),1));
      let w=weights[0].map((row,i)=>row.map((_,j)=>weights.reduce((s,z,k)=>s+z[i][j]*factors[k],0)));
      // Alternative contact rule. Blend learned power between the two
      // endpoint tissues. Keep polarity when both ends agree.
      if(cut.power){
        const f=(t-knots[1])/(knots[0]-knots[1]);
        w=weights[0].map((row,i)=>row.map((v,j)=>{
          const u=weights[1][i][j];
          return Math.sign(f*v+(1-f)*u)*Math.sqrt(f*v*v+(1-f)*u*u);
        }));
      }
      if(cut.equal)w=weights[0];
      if(!cut.raw)w=w.map(row=>row.map(v=>v/Math.max(1e-12,Math.hypot(...row))));
      taps.set(t,w);
    }
    const [s,d]=send(receive([u,v]),taps.get(t));
    return [s,cut.pool?0:d];
  }
  function modes(line,inverse=false){
    const x=line.slice();
    function visit(lo,hi){
      if(hi-lo<2)return;
      const m=(lo+hi)>>1;
      const step=()=>{[x[lo],x[m]]=pair(x[lo],x[m],m-lo,hi-m);};
      if(inverse)step();
      visit(lo,m);visit(m,hi);
      if(!inverse)step();
    }
    visit(0,x.length);return x;
  }
  return {learn,pair,modes,save:()=>({seed:g.seed,weights})};
}

export function run({board,saved,lessons,cut,signals=[],lines=[],painting,gates}){
  const brain=artist(board,saved,cut);
  if(lessons){lessons.forEach(brain.learn);return brain.save();}
  if(gates){
    return gates.map(([a,b,c,d])=>{
      const left=brain.pair(a,b)[1],right=brain.pair(c,d)[1];
      return Math.min(Math.abs(left),Math.abs(right))<1e-8?null:Number(left*right<0);
    });
  }
  if(painting){
    const {recipe:p,channels}=painting;
    const ids=p.route;
    if(p.format!=="artist-render-v1"||new Set(ids).size!==ids.length||!ids.length||
      ids.some(i=>!Number.isInteger(i)||!channels[i])||
      [p.contour,p.material,p.texture].some(x=>!Number.isFinite(x)||x<0||x>2))
      throw Error("invalid render genome");
    const result=structuredClone(channels);
    const width=[];
    function span(a,b){
      if(b-a<2)return;
      const m=(a+b)>>1;
      width[m]=b-a;span(a,m);span(m,b);
    }
    span(0,ids.length);
    for(let k=0;k<2;k++){
      const x=brain.modes(ids.map(i=>channels[i][k]));
      const edit=x.map((v,j)=>{
        if(k===0)return j&&width[j]<=4?v*p.contour:v;
        return v*(j===0?p.material:width[j]<=4?p.texture:1);
      });
      brain.modes(edit,true).forEach((v,j)=>result[ids[j]][k]=v);
    }
    return result;
  }
  return {signals:signals.map(x=>brain.pair(...x)),lines:lines.map(x=>{
    const code=brain.modes(x);return {code,back:brain.modes(code,true)};
  })};
}
