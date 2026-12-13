import {fits,makeSchooledReflex,save} from './local_port.mjs';
import assert from 'node:assert/strict';
import {run} from './pilot.cjs';
import {Pilot} from './snapshot/docs/bolt/echo-pilot.js';
import {simulate} from './curves.cjs';
const original=Pilot.prototype.step;
function live(opts){
 const agents=fits.map(({part})=>makeSchooledReflex(part));
 const cut=makeSchooledReflex(fits[0].part);
 const hist=[],slots=[];
 let t=null,b=0,wrong=0,energy=0;
 Pilot.prototype.step=function(packet){
  const out=original.call(this,packet);
  hist.push(Math.round(packet.pose.pos[0]*1000));
  if(out.pulse&&this.brain.memory.late){assert.equal(t,null);t=packet.tick;}
  if(t!==null&&packet.tick-t<10){
   const k=packet.tick-t;
   if(k%5===0){
    const v=hist.at(-1)-hist.at(-6);
    const stimulus=k===0?-v:0;
    const accepted=b!==0;
    const slower=k>0&&Math.abs(v)<Math.abs(slots[0].v);
    const relief=slower?-Math.sign(b):0;
    const votes=agents.map(step=>step(stimulus,relief,accepted));
    for(const vote of votes)assert.deepEqual(vote,votes[0]);
    const disconnected=cut(stimulus,0,false);
    b=100*votes[0].action;
    slots.push({v,stimulus,accepted,slower,relief,votes,disconnected,b});
   }
   out.wheels=this.wheels=[b,b];
   energy+=b*b;
   wrong+=Number(b*packet.pose.velocity[0]>0);
  }
  return out;
 };
 let rows;
 try{rows=run(opts,'direct').rows;}finally{Pilot.prototype.step=original;}
 assert.equal(t,opts.taps[1]);
 assert(!rows.some(r=>r.wall||r.fault));
 assert.deepEqual(rows.filter(r=>r.pulse).map(r=>r.tick),opts.taps);
 const path=rows.slice(t+1,t+11).reduce((z,r,i)=>z+1000*Math.abs(r.pos[0]-rows[t+i].pos[0]),0);
 return {slots,wrong,energy,path,t,retreat:rows[t+80].projection<0,final:rows[t+80].projection};
}
const rows=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])
for(const gap of [43,47,49])for(let i=0;i<4;i++){
 const opts={seed,floor,taps:[105,105+gap],length:235,mode:'hungry',strength:.24,
   world:94600+gap*10+i,angle:(i%2)*Math.PI+[-.23,.42,-.65,.75][i]};
 const local=live(opts),v=local.slots[0].v;
 const reflex=simulate(opts,Math.abs(v)<=5?1:3),base=simulate(opts,-1);
 assert.equal(reflex.v,v);
 rows.push({opts,local,reflex,base});
}
save(process.argv[2],rows);
