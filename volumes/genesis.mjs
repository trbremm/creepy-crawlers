// Isolated live subassembly. Only Voice tissue propagates impulses.
// No word strings, source graph, conventions or expected decisions.
import {tissue} from "./voice.mjs";
const range=(n,start=0)=>Array.from({length:n},(_,i)=>start+i);
const blank=()=>Array.from({length:100},()=>[0,0]);

export function develop({lexical,ordinary:mesh},saved=blank()){
  if(saved.length!==100 || !saved.every(r=>r.length===2 && r.every(Number.isFinite)))
    throw Error("Invalid state");
  const w=structuredClone(saved);
  // Start and the sign of the turn are distinct retinal and motion inputs.
  const scene=tissue({...mesh,substeps:5}), motor=tissue({...mesh,substeps:3});
  const clocks=[3,4,5].map(substeps=>tissue({...lexical,substeps}));
  const face=range(25,100), eye=[0,4,20,24], distal=eye.map(x=>100+x);
  const gain=n=>mesh.damping*mesh.axial**n;
  let trace=null;
  function predict({cue,start,direction}, {clock=4,cut=false,blind=false,detail=false}={}){
    if(!(cue===null || (Number.isInteger(cue)&&cue>=0&&cue<24)) ||
       ![0,3].includes(start)||![-1,1].includes(direction))throw Error("Bad stimulus");
    const a=clocks[clock-3].pulse([cue??0],[cue===null?0:1],face,{split:cut});
    const b=scene.pulse(eye,[+(start===0),+(start===3),+(direction<0),+(direction>0)],distal);
    return combine(a,b,blind,detail);
  }
  function combine(a,b,blind=false,detail=false){
    const drive=[0,0];
    trace=[];
    for(let i=0;i<25;i++)for(let j=0;j<4;j++){
      const n=4*i+j;
      const activity=a[i]/gain(3)*b[j]/gain(4);
      trace.push(activity);
      for(let k=0;k<2;k++)drive[k]+=activity*w[n][k];
    }
    const loads=motor.pulse([100,124],blind?[0,0]:drive,[150,174]);
    const pick=loads[0]===loads[1]?null:loads[0]>loads[1]?0:3;
    return {pick,loads,...(detail?{wave:a,scene:b,drive}: {})};
  }
  function reveal(retina,freeze=false){
    if(!trace||retina.length!==2||!retina.every(v=>v===0||v===1)||retina[0]+retina[1]!==1)
      throw Error("Invalid reveal");
    strengthen(retina,freeze);
  }
  function strengthen(retina,freeze){
    const echo=scene.pulse([0,4],retina,[100,104]);
    if(!freeze)for(let i=0;i<trace.length;i++)for(let k=0;k<2;k++)
      w[i][k]+=.125*trace[i]*echo[k]/gain(4);
    trace=null;
  }
  // Re-enter through the same reciprocal spring lattice. No external cue or target.
  function sleep(state,g,arm){
    const random=()=>{
      state.rng=(Math.imul(state.rng,1664525)+1013904223)>>>0;
      return state.rng/4294967296;
    };
    function choose(weights){
      const sum=weights.reduce((a,b)=>a+b,0);
      if(!sum)return -1;
      let p=random()*sum;
      for(let i=0;i<weights.length;i++)if((p-=weights[i])<0)return i;
      return weights.length-1;
    }
    const previous=arm==="open"?[0,0]:state.last;
    const activity=w.map(row=>row.reduce((s,v,k)=>s+v*(g.tonic+previous[k]),0));
    const sites=face.map((_,i)=>activity.slice(i*4,i*4+4).reduce((a,b)=>a+b,0));
    const i=choose(sites);
    if(i<0||arm==="quiet"){state.last=[0,0];return null;}
    const features=activity.slice(4*i,4*i+4);
    const start=choose(features.slice(0,2)), turn=choose(features.slice(2));
    if(start<0||turn<0)throw Error("Incomplete feature pair");
    const inputs=range(24);
    const echoes=clocks[1].pulse([face[i]],[1],inputs,{split:arm==="cut"});
    const mass=echoes.reduce((a,b)=>a+b,0);
    const a=clocks[1].pulse(inputs,echoes.map(x=>mass?x/mass:0),face);
    const b=scene.pulse(eye,[1-start,start,1-turn,turn],distal);
    const {pick,loads}=combine(a,b);
    const total=loads[0]+loads[1];
    state.last=loads.map(v=>total?v/total:0);
    strengthen(state.last,arm==="frozen");
    return {site:face[i],echo:inputs.filter(j=>echoes[j]>0),start:start*3,
            direction:2*turn-1,pick,loads};
  }
  return {predict,reveal,sleep,save:()=>structuredClone(w)};
}
