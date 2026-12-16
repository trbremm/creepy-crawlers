// Copied from volumes/curious.mjs by frankenbolt-dents/export_toy.py. Do not edit.
/** T1. Direction-selective local adaptation and an unsigned light-change receptor. */
import {field} from '../tissue.mjs';

export function develop(board,saved){
  const {geometry:{xyz},body,material,part}=board;
  const axes=board.bonds.map(([a,b,len])=>xyz[b].map((x,i)=>(x-xyz[a][i])/len));
  const zero=()=>axes.map(()=>0);
  const s=saved?structuredClone(saved):{time:null,light:null,familiar:zero(),bend:zero(),
    activity:Array(part.weights.n).fill(0)};
  return {save:()=>structuredClone(s),sense(sample,cut={}){
    const {t,light,velocity:[vx,vy]}=sample;
    const first=s.time===null;
    const dt=first ? .1 : t-s.time;
    if(![t,light,vx,vy,dt].every(Number.isFinite)||light<0||dt<=0||dt>.4)throw Error('invalid receptor');
    const change=cut.eye?0:Math.tanh(4*Math.abs(Math.log((light+1)/((s.light??light)+1))));
    s.time=t;s.light=light;
    const incoming=zero();
    if(body.ports)for(const [name,{sites,scale}] of Object.entries(body.ports)){
      const values=sample.ports?.[name];
      if(values==null||cut.sensor===name)continue;
      if(!Array.isArray(values)||values.length!==scale.length||!values.every(Number.isFinite))
        throw Error('bad receptor '+name);
      const gain=name.startsWith('applied_')?body.whole.feedback_gain:body.whole.afferent_gain;
      incoming[sites[0]]=gain*.25;
      values.forEach((value,i)=>incoming[sites[i+1]]=gain*Math.tanh(value/scale[i]));
    }
    const heat=xyz.map(()=>0), degree=xyz.map(()=>0);
    board.bonds.forEach(([a,b],k)=>{
      heat[a]+=s.bend[k];heat[b]+=s.bend[k];degree[a]++;degree[b]++;
    });
    let x=0,y=0;
    const mix=1-Math.exp(-dt*material.diffusion),relax=Math.exp(-dt/body.recovery);
    const {habituation,renewal_s}=body.exploration;
    board.bonds.forEach(([a,b],k)=>{
      const [u,v,w]=axes[k];
      const motion=first?0:Math.max(0,Math.tanh((u*vx+v*vy)/body.drive));
      const around=.5*(heat[a]/degree[a]+heat[b]/degree[b]);
      const trace=s.familiar[k]=cut.memory?0:1-(1-s.familiar[k]*Math.exp(-dt/renewal_s))*
        Math.exp(-dt*habituation*material.plasticity*motion);
      const receptor=body.ambient_light.coupling*change*w+incoming[k];
      const strain=s.bend[k]=relax*(s.bend[k]+mix*(around-s.bend[k]))+(1-relax)*(1-trace+receptor);
      x+=u*strain;y+=v*strain;
    });
    const scale=(cut.drive?0:body.drive)/Math.sqrt(x*x+y*y+.35);
    const input=[x*scale,y*scale];
    let arrow;
    for(let i=0;i<2;i++){
      const r=field(part,s.activity,input,[0,0]);s.activity=r.next;arrow=r.arrow;
    }
    let speed=cut.motor?0:Math.hypot(...arrow);
    const heading=Math.atan2(arrow[1],arrow[0]);
    let actions;
    if(body.ports){
      // Spatial readouts. No port has a target colour, heading, or message.
      const tap=i=>Math.tanh(body.whole.expression_gain*(
        s.bend[(i*19+3)%axes.length]-s.bend[(i*23+1)%axes.length]+
        24*s.activity[(i*7+1)%s.activity.length]));
      const byte=(i,limit)=>Math.round((1+tap(i))*limit/2);
      const rgb=i=>[0,1,2].map(j=>byte(i+j,32));
      const brake=speed<.005||tap(0)<-.72;
      if(brake||cut.effector==='roll')speed=0;
      actions={roll:[speed,heading],brake:[Number(brake)],
        wheels:brake||cut.motor?[0,0]:[1,2].map(i=>Math.round(20*tap(i))),
        front:rgb(3),back:rgb(6),matrix:[byte(9,7),byte(10,7),...rgb(11)],
        ir:[byte(14,255),...[15,16,17,18].map(i=>byte(i,1))]};
      if(cut.effector && cut.effector in actions)actions[cut.effector]=actions[cut.effector].map(()=>0);
    }
    return {speed,heading,actions,change,input,
      familiar:s.familiar.reduce((t,v)=>t+v,0)/axes.length,
      deformation:Math.hypot(...s.bend),activity:Math.hypot(...s.activity)};
  }};
}

