import {createTwin} from '../docs/sphero/twin.mjs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const cuts={wide:{},lumen:{},parent:{muteRecoil:true},sparkII:{muteRecoil:true,fixedEye:true,noAnchor:true,noBody:true},
  noCuriosity:{noCuriosity:true},fixed:{fixedEffort:true},matched:{muteRecoil:true}};
export function trial(grow,{board,seed,mode,open,budget,restart}){
  if(restart){
    const b=grow(board,restart.state);
    const outputs=restart.packets.map(p=>b.sense(p));
    return [hash(outputs),hash(b.save())];
  }
  const start=open?[.5,.5]:seed%2?[.038,.038]:[.196,.154];
  const twin=createTwin({parameters:{width:open?1:.234,height:open?1:.192,
    velocityNoise:.0006,motorTau:.18+.02*(seed%4)},seed,start});
  const brain=grow(board),places=new Set(),rows=[],packets=[],outputs=[];
  let roll=[0,0],obs=twin.observe(),state,run=0,longest=0;
  const cut=cuts[mode];
  assert(cut);
  for(let k=0;k<256;k++){
    const xy=twin.snapshot().robot.position,pos=xy.map((x,j)=>x-start[j]);
    const v=obs.velocity.map((x,j)=>x+.0015*Math.sin(seed+2*j));
    const u=xy[0]*52+seed,w=xy[1]*68-seed;
    const light=(k<4?180:k<130?40:110)*Math.exp(.32*Math.sin(u)+.22*Math.cos(w));
    const z=1+.1*Math.sin(w)*Math.cos(u)+.008*Math.cos(k*11+seed);
    const p={t:k/10,light,velocity:v,ports:{velocity:v,applied_roll:roll,
      speed:[Math.hypot(...v)],accelerometer:[0,0,z]}};
    if(k===128&&mode==='lumen'&&seed===3701&&!open)state=brain.save();
    const o=brain.sense(p,cut);
    if(state){packets.push(p);outputs.push(o);}
    assert.deepEqual(o.actions.roll,[o.speed,o.heading]);
    const requested=Math.min(255,Math.round(936*o.speed));
    if(o.actions.brake[0])assert.equal(requested,0);
    const motor=o.actions.brake[0]?0:(budget?.[k]??requested);
    const angle=Math.round(o.heading*180/Math.PI),heading=angle*Math.PI/180,speed=motor/936;
    const surfaceAcceleration=k%93===39?[1.1*Math.cos(seed+k),1.1*Math.sin(seed+k)]:[0,0];
    const drag=k%160>=62&&k%160<108;
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    obs=twin.interval({speed,heading},{surfaceDrag:drag?7:0,surfaceAcceleration},20);
    const travel=Math.hypot(...twin.snapshot().robot.position.map((x,j)=>x-xy[j]));
    const stall=motor>0&&travel<.0004;
    run=stall?run+1:0;longest=Math.max(longest,run);
    places.add(pos.map(x=>Math.round(x/.016)).join(','));
    rows.push({motor,angle,travel,stall,drag,away:Math.hypot(...pos)>.045});
  }
  const total=f=>rows.reduce((s,r)=>s+f(r),0);
  return {seed,mode,open,longest,places:places.size,stalls:total(r=>+r.stall),
    travel:total(r=>r.travel),motor:total(r=>r.motor)/256,escaped:rows.some(r=>r.away),
    dragError:total(r=>r.drag?Math.abs(r.travel*10-board.body.drive):0)/total(r=>+r.drag),
    hash:hash(rows),commands:rows.map(r=>[r.motor,r.angle]),
    restart:state?{state,packets,expected:[hash(outputs),hash(brain.save())]}:undefined};
}
