// Five separate elastic lattices. Only the walls are shared.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';

const {mesh,mobility,swelling}=JSON.parse(readFileSync(0,'utf8'));
if (!(0<=mobility && mobility<=.25 && 0<=swelling && swelling<=.5))
  throw Error('mobility 0..0.25, swelling 0..0.5');
const sites=Array.from({length:mesh.shape.reduce((a,b)=>a*b)},(_,i)=>i);
const farFace=sites.slice(-25), inlet=mesh.inputs[0], ticks=64;
const zero=()=>Array(5).fill(0);
const sum=a=>a.reduce((s,x)=>s+x,0);

function trial({source=1,sign=1,delay=0,wall=mobility,leak=0,replay,
                restart=-1,probe=true,gate=true,compressionOnly=false,reset=false}={}) {
  const materials=zero().map(()=>({...mesh}));
  let organs=materials.map((m,i)=>{
    const state=tissue(m).save();
    // Initial velocity is the only sender stimulus. Leakage is a comparison.
    state.v[inlet]=i===source ? sign : i===0 ? sign*leak : 0;
    return tissue(m,state);
  });
  let volume=zero().map(()=>1);
  const pressure=[],response=[],space=[];
  for(let t=0;t<ticks;t++){
    if(reset && t===delay) volume.fill(1);
    if(t===restart){
      const saved=JSON.parse(JSON.stringify({volume,states:organs.map(o=>o.save())}));
      volume=saved.volume;
      organs=materials.map((m,i)=>tissue(m,saved.states[i]));
    }
    const p=organs.map((o,i)=>{
      const power=o.displacement(sites).reduce((s,x)=>s+x*x,0)/sites.length;
      const preferred=1+swelling*power/(power+.005);
      return preferred-volume[i];
    });
    pressure.push(p);
    space.push(volume.slice());
    // Simultaneous wall flux. Positive pressure expands into the neighbour.
    for(let i=0;i<4;i++){
      const move=wall*(p[i]-p[i+1]);
      volume[i]+=move;
      volume[i+1]-=move;
    }
    if(Math.abs(sum(volume)-5)>1e-12 || volume.some(v=>!(v>0))) throw Error('volume drift');
    organs.forEach((o,i)=>{
      const stress=i===0 && replay ? replay[t] : p[i];
      materials[i].damping=gate ? Math.min(.98,mesh.damping*Math.exp(-(compressionOnly ? Math.max(0,stress) : stress))) : mesh.damping;
      o.step(i===0 && t===delay && probe ? {message:[0]} : {});
    });
    response.push(Math.max(...organs[0].displacement(farFace).map(Math.abs)));
  }
  return {pressure,response,space,peak:Math.max(...response)};
}

const sweep=[];
for(const delay of [0,1,2,3,4,6,8,10,12,16,20,24,32]){
  const base=trial({delay,sign:0}), near=trial({delay}), far=trial({delay,source:4});
  const delta=near.pressure.map((p,t)=>p[0]-base.pressure[t][0]);
  const replay=base.pressure.map((p,t)=>p[0]+delta[(t+ticks-16)%ticks]);
  const change=r=>100*(r.peak/base.peak-1);
  const clamp=trial({delay,wall:0});
  const positive=trial({delay,compressionOnly:true});
  const idle=trial({delay,compressionOnly:true,sign:0});
  const stationary=base.pressure.map(p=>p[0]+sum(delta)/ticks);
  sweep.push({delay,base:base.peak,near:change(near),far:change(far),
    reset:change(trial({delay,reset:true})),
    positiveOnly:100*(positive.peak/idle.peak-1),
    constant:change(trial({delay,replay:stationary})),
    prestress:near.pressure[delay][0],shifted:change(trial({delay,replay})),
    clamped:100*(clamp.peak/trial({delay,wall:0,sign:0}).peak-1)});
}
const live=trial({delay:4});
const match=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
console.log(JSON.stringify({mobility,swelling,sweep,
  silent:{insulated:trial({probe:false}).peak,leak:trial({probe:false,leak:.05}).peak},
  polarity:match(live,trial({delay:4,sign:-1})),
  restart:match(live,trial({delay:4,restart:3})),
  disconnected:match(trial({gate:false}).response,trial({gate:false,sign:0}).response),
  trace:live.pressure.map((p,t)=>[t,...p,...live.space[t],live.response[t]])}));
