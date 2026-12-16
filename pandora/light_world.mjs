// Virtual apparatus only. The learner receives the frames, never the truth table.
import {createTwin} from '../docs/sphero/twin.mjs';

export function random(seed){
  let x=seed>>>0;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)/4294967296);
}
export function room(seed, id, baseline){
  const u=random(seed*817+id*751);
  return {angle: [23,131,254][id]+u()*22, gradient:[64,76,51][id],
    directional:[1.2,2.4,1.8][id], occlusion:[.2,.7,.5][id],
    tiltGain:[.25,-.28,.45][id], drag:[.24,1.5,.7][id],
    noise:.35, lag:id, baseline, shadow:0, lampChange:0};
}

// All actions start from a common marked pose. Motion along the segment
// remains closed-loop physics, including coasting and rolling resistance.
export function simulate(a,env,seed,intervention={}){
  const rand=random(seed);
  const w=createTwin({start:[5,5],parameters:{width:10,height:10,observeEvery:1,rollingDrag:env.drag}});
  const phi=env.angle*Math.PI/180;
  const frames=[], truth=[], light=[];
  const sensed=(x,y,yaw,pitch,roll)=>env.gradient*(x*Math.cos(phi)+y*Math.sin(phi))+
    env.directional*(Math.cos(yaw-phi)-Math.cos(phi))+
    env.tiltGain*pitch-env.occlusion*(1-Math.cos(roll));
  let yaw=0;
  const length=36;
  for(let i=0;i<=length;i++){
    const t=i/10, o=w.observe(), x=o.position[0]-5, y=o.position[1]-5;
    const pitch=20*o.velocity[0],roll=y/.036;
    const push=t>=.3&&t<.3+a.seconds;
    const back=a.back&&t>=1.8&&t<1.8+a.seconds;
    const sign=push?1:back?-1:0;
    const cmd={units:sign*a.units,heading:a.angle,rotation:sign*a.turn};
    const applied=intervention.block?{...cmd,units:0,rotation:0}:cmd;
    const motion=sensed(x,y,yaw,pitch,roll);
    const external=(intervention.lampTrace?.[i]??0)+env.lampChange*Math.min(1,Math.max(0,(t-.6)/.6))
      -env.shadow*Math.min(1,Math.max(0,(t-.7)/.5),Math.max(0,(4.1-t)/.8));
    light.push({motion,external});
    const v=light[Math.max(0,i-env.lag)];
    frames.push({t,x,y,vx:o.velocity[0],vy:o.velocity[1],acc:o.acceleration,
      pitch,roll,yaw,command:cmd,applied,
      light:Math.max(0,env.baseline+v.motion+v.external+env.noise*(2*rand()-1))});
    truth.push(v);
    if(i===length)break;
    for(let k=0;k<20;k++){
      yaw+=applied.rotation*.005;
      w.step({speed:Math.abs(applied.units)/200,heading:applied.heading+(applied.units<0?Math.PI:0)},
        {surfaceAcceleration:intervention.shove && push?[.58,0]:[0,0]});
    }
  }
  return {frames,truth};
}
