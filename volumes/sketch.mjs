import {tissue} from './voice.mjs';

// Repeat the same physical receptor and motor arrays across a larger sheet.
// No shape coordinates, reader label, reference strokes or cost in the brain.
export function sketch({gene:g,organ},saved){
  const {tissue:m,receptors,sites}=organ;
  const eye=tissue({...m,substeps:g.retina.clock-1}),hand=tissue({...m,substeps:g.retina.output_ticks});
  const tips=sites.map(i=>i+50);
  let seed=g.retina.seed;
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const W=g.width,H=g.height,n=W*H;
  const arms=g.directions.flatMap(([dx,dy])=>g.pressures.map(pressure=>({dx,dy,pressure})));
  const width=g.horizon+1,size=width*(g.gains?.length??1);
  const state=saved?structuredClone(saved):{
    seed,fields:arms.map(()=>Array.from({length:81},()=>.002*random())),
    duration:Array.from({length:size},()=>.001*random()),trials:0};
  if(state.seed!==g.retina.seed||state.fields.length!==arms.length||
     state.fields.some(a=>a.length!==81||a.some(v=>!Number.isFinite(v)||Math.abs(v)>1))||
     state.duration.length!==size||state.duration.some(v=>!Number.isFinite(v)||Math.abs(v)>5))
    throw Error("invalid sketch contacts");
  function pass(data,sensory,cut={}){
    const packet=Array(25).fill(0),out=[];
    for(let i=0;i<data.length;i+=25){
      for(let j=0;j<25;j++)packet[j]=data[i+j]??0;
      const a=sensory?eye.pulse(receptors,packet,sites,cut):hand.pulse(sites,cut.muteMotor?Array(25).fill(0):packet,tips);
      const scale=m.damping*m.axial**(sensory?4:2);
      for(let j=0;j<25&&i+j<data.length;j++)out.push(a[j]/scale);
    }
    return out;
  }
  function winner(x){
    const a=pass(x,false);
    return a.reduce((k,v,j)=>v>a[k]?j:k,0);
  }
  // Motor exploration. The body returns only the actually observed local mark.
  function babble(){
    const a=winner(arms.map(()=>random()));
    return {a,dx:arms[a].dx,dy:arms[a].dy,pressure:arms[a].pressure};
  }
  function observe(a,mark){
    const seen=pass(mark,true);
    state.fields[a].forEach((w,i)=>state.fields[a][i]+=g.gain*(seen[i]-w));
  }
  // A contact for each possible movement duration learns its own net return.
  function reinforce(t,reward,k=0){
    t+=k*width;
    state.duration[t]+=g.gain*(reward-state.duration[t]);
    state.trials++;
  }
  function plan(cut){return cut.muteMotor?0:winner(state.duration);}
  function intention(){
    const a=plan({});
    return {limit:a%width,k:Math.floor(a/width)};
  }
  // Match a learned stroke field to unmet surface pressure.
  // For each starting site the strongest movement excites its motor.
  function move(target,paper,cut={},k=0){
    const x=pass(target.map((v,i)=>(cut.blind?0:v)-(cut.dry?0:paper[i])),true,cut);
    if(k){
      const [power,inhibit]=g.gains[k];
      const raw=pass(cut.blind?target.map(()=>0):target,true,cut);
      const ink=pass(cut.dry?paper.map(()=>0):paper,true,cut);
      for(let i=0;i<n;i++){
        let near=0;
        for(let b=-3;b<=3;b++)for(let a=-3;a<=3;a++){
          const j=i+b*W+a;
          if(j>=0&&j<n&&i%W+a===j%W)near+=ink[j]/(1+a*a+b*b);
        }
        x[i]=Math.max(0,raw[i])**power-ink[i]-inhibit*near;
      }
    }
    const loads=new Float64Array(n),ids=new Int32Array(n);
    const active=state.fields.map(row=>row.map((v,j)=>[v,j%9-4,Math.floor(j/9)-4]).filter(([v])=>v>.005));
    for(let i=0;i<n;i++){
      const u=i%W,v=Math.floor(i/W);
      for(let a=0;a<active.length;a++){
        const {dx,dy}=arms[a];
        if(u+4*dx>=W||v+4*dy>=H||v+4*dy<0)continue;
        let excitation=0;
        for(const [w,b,c] of active[a]){
          if(u+b>=0&&u+b<W&&v+c>=0&&v+c<H)excitation+=w*(2*x[i+b+W*c]-w);
        }
        if(excitation>loads[i]){loads[i]=excitation;ids[i]=a;}
      }
    }
    const signals=pass(loads,false,cut);
    const i=signals.reduce((k,v,j)=>v>signals[k]?j:k,0);
    if(signals[i]<=0)return null;
    return {i,...arms[ids[i]]};
  }
  return {intention,babble,observe,move,reinforce,plan,save:()=>structuredClone(state)};
}
