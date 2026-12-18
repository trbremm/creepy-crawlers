// Offline apparatus. Only simulated motion and actuator feedback enter the volume.
import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import {contact,encode} from './prism_arena.mjs';

const {hypot,cos,sin,PI}=Math;
const bearing=v=>Math.atan2(v[1],v[0]);
const delta=(a,b)=>a.map((x,j)=>x-b[j]);
const length=16;

export function simulate(grow,{board,state,seed},probe){
  const phase=seed*2.39996323;
  const start={p:[0,0],v:[.03*cos(phase),.03*sin(phase)],roll:[0,0],
    drive:{speed:0,heading:0},prev:[0,0]};
  function episode(saved,body,offset,n,kind,post,observe){
    const b=structuredClone(body), brain=grow(board,structuredClone(saved)), rows=[];
    const config={...DEFAULT,motorTau:.18,traction:kind==='slip' ? .012 : DEFAULT.traction};
    for(let i=0;i<n;i++){
      const k=offset+i;
      let hit=false;
      for(let j=0;j<20;j++){
        b.v=freeRollVelocity(b.v,b.drive,config);
        b.p=b.p.map((x,d)=>x+b.v[d]*config.dt);
        if(kind==='post'&&contact(b,post,true))hit=true;
      }
      const velocity=b.v.slice(), acceleration=delta(velocity,b.prev).map(x=>10*x);
      const ports={velocity,acceleration,position:b.p.slice(),speed:[hypot(...velocity)],
        applied_roll:b.roll,accelerometer:[...acceleration.map(x=>x/9.81),1],
        attitude:[0,0,b.drive.heading*180/PI]};
      if(b.led)ports.applied_leds=b.led;
      if(b.tx)ports.applied_ir=b.tx;
      const packet={t:k/10,light:0,velocity,ports};
      if(observe)observe(structuredClone(packet));
      const out=brain.sense(packet,{eye:true});
      const {front,back,ir}=out.actions;
      const write=k%4===0;
      if(write)b.led=front.concat([0,0,back[2]]);
      b.tx=encode(ir);
      const heading=Math.round(out.heading*180/PI)*PI/180;
      const speed=kind==='rest'?0:Math.round(out.speed*936)/936;
      const turn=b.drive.speed&&speed?Math.acos(Math.max(-1,Math.min(1,cos(heading-b.drive.heading))))*180/PI:0;
      rows.push({hit,write,blue:back[2],error:out.aster.error,atlas:out.atlas.error,
        turn,progress:100*hypot(...delta(b.p,body.p)),speed});
      b.drive={speed,heading};
      b.roll=[speed*cos(heading),speed*sin(heading)];
      b.prev=velocity;
    }
    return {state:brain.save(),body:b,rows};
  }
  const offset=20+seed%4;
  const warm=episode(state,start,0,offset,'open');
  const b=warm.body;
  // Place the near face halfway along the first free integration step.
  const v=freeRollVelocity(b.v,b.drive,{...DEFAULT,motorTau:.18});
  const angle=bearing(v), gap=.069+hypot(...v)*DEFAULT.dt/2;
  const post={p:b.p.map((x,i)=>x+gap*[cos(angle),sin(angle)][i]),v:[0,0],r:.033};
  const run=(s,k,mode,observe)=>episode(s,b,k,length,mode,post,observe);
  const open=run(warm.state,offset,'open'), first=run(warm.state,offset,'post');
  if(probe){
    if(!first.rows[0].hit)throw Error('missing first contact');
    return probe({open,first,run,episode,offset:offset+length});
  }
  const slip=run(warm.state,offset,'slip');
  // Reset only the apparatus and approach, preserving each volume's history.
  const repeat=run(first.state,offset+length,'post');
  const aged=run(open.state,offset+length,'post');
  const removed=run(first.state,offset+length,'open');
  const clear=run(open.state,offset+length,'open');
  for(const trial of [first,repeat,aged])if(!trial.rows[0].hit)throw Error('missed contact');
  return Object.fromEntries(Object.entries({open,first,slip,repeat,aged,removed,clear}).map(([k,e])=>[k,e.rows]));
}
