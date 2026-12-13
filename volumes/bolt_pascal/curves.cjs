'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const original=Pilot.prototype.step;
const actions=[[0,0],[50,0],[50,50],[100,0],[100,100]];
const mm=x=>Math.round(x*1000);
const cost=([x,y],a)=>Math.abs(x)+Math.abs(y-x)+Math.max(0,-x)+Math.max(0,x-y)+actions[a].reduce((z,v)=>z+(v/100)**2,0);
function simulate(opts,a){
  let t=null,v,dir,wrong=0,energy=0,samples=[],x0;
  Pilot.prototype.step=function(packet){
    const out=original.call(this,packet);
    const x=mm(packet.pose.pos[0]);
    samples.push(x);
    if(out.pulse&&this.brain.memory.late){
      assert.equal(t,null);
      t=packet.tick;x0=x;
      v=x-samples.at(-6);dir=Math.sign(v);
    }
    if(t!==null&&packet.tick<t+10){
      const k=packet.tick-t;
      if(a>=0||(a===-2&&k<5)){
        const b=-dir*(a===-2?100:actions[a][Math.floor(k/5)]);
        this.wheels=out.wheels=[b,b];
      }
      const [l,r]=out.wheels;
      energy+=(l*l+r*r)/2;
      if((l+r)*packet.pose.velocity[0]>0)wrong++;
    }
    return out;
  };
  let rows;
  try{rows=run(opts,'direct').rows;}finally{Pilot.prototype.step=original;}
  assert(t===opts.taps[1]&&v!==0);
  assert(!rows.some(r=>r.wall||r.fault));
  const curve=[5,10].map(i=>dir*(samples[t+i]-x0));
  const delta=rows.slice(t+1,t+11).map((r,i)=>dir*1000*(r.pos[0]-rows[t+i].pos[0]));
  return {v,t,curve,cost:a<0?null:cost(curve,a),wrong,energy,
    path:delta.reduce((x,d)=>x+Math.abs(d),0),back:delta.reduce((x,d)=>x+Math.max(0,-d),0),
    retreat:rows[t+80].projection<0,final:rows[t+80].projection,
    wheels:rows.slice(t,t+10).map(r=>r.wheels),events:rows.filter(r=>r.pulse).map(r=>r.tick)};
}
function fixtures(dev){
  const out=[];
  for(const seed of dev?[1,2]:[1,2,3])for(const floor of ['nominal','slick'])
  for(const gap of dev?[41,46,49]:[42,45,48,49])for(let i=0;i<4;i++){
    const angle=(i%2)*Math.PI+(dev?[.03,-.29,.56,-.78]:[-.12,.37,-.49,.69])[i];
    out.push({seed,floor,taps:[105,105+gap],length:235,mode:'hungry',strength:.24,
      world:(dev?89100:90100)+gap*10+i,angle});
  }
  return out;
}
function alternatives(opts){
  const results=actions.map((_,i)=>simulate(opts,i));
  assert(results.every(x=>x.v===results[0].v));
  return results;
}
const save=(file,data)=>fs.writeFileSync(file,JSON.stringify(data),{flag:'wx'});
if(require.main===module)save(process.argv[2],fixtures(true).map(opts=>({opts,results:alternatives(opts)})));
module.exports={simulate,fixtures,alternatives,save,cost,actions};
