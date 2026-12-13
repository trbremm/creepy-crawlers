'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {run}=require('./pilot.cjs');
const {trial,firstDiff}=require('./drive.cjs');
const {evaluate}=require('./repeats.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {RollingBall,dt}=require('./snapshot/docs/bolt/twin.js');
assert.equal(dt,.02);
const pilot=Pilot.prototype.step,roll=RollingBall.prototype.step;
class Brake {
  constructor(kind){this.kind=kind;this.history=[];this.remaining=0;this.blank=0;}
  request(pulse,late){
    if(pulse){
      this.blank=3;
      this.remaining=late?5:0;
      const sum=this.history.reduce((x,y)=>x+y,0);
      const acc=this.kind==='acc';
      this.value=acc?sum*.02*9.81:sum/32;
      this.force=Math.abs(this.value)>(acc?.015:15)?-100*Math.sign(this.value):0;
    }
    if(this.remaining){this.remaining--;return this.force;}
    return 0;
  }
  observe(x){
    this.history.push(this.blank&&this.kind==='acc'?0:x);
    if(this.blank)this.blank--;
    if(this.history.length>32)this.history.shift();
  }
}
function sensed(opts,kind){
  const b=new Brake(kind),marks=[];
  Pilot.prototype.step=function(packet){
    const out=pilot.call(this,packet);
    assert(!out.fault);
    const late=!!this.brain.memory.late;
    const force=b.request(out.pulse,late);
    if(force){
      assert(!this.goal&&this.age<5&&late);
      out.wheels=this.wheels=[force,force];
    }
    b.observe(kind==='acc'?packet.acc[0]:(out.wheels[0]+out.wheels[1])/2);
    // Evaluation only, after the action.
    if(force||(out.pulse&&late)){
      const {velocity:[x,y],th}=packet.pose;
      marks.push({tick:packet.tick,value:b.value,force,forward:x*Math.cos(th)+y*Math.sin(th)});
    }
    return out;
  };
  try{return {rows:run(opts,'direct').rows,marks};}finally{Pilot.prototype.step=pilot;}
}
function match(opts,group){
  if(group==='blocked')RollingBall.prototype.step=function(){};
  try{
    const base=run(opts).rows;
    const score=r=>opts.taps.length===2?evaluate(r,opts):{events:r.filter(x=>x.pulse).map(x=>x.tick)};
    const rec={opts,group,base:score(base)};
    for(const kind of ['ideal','cmd','acc']){
      const {rows,marks}=kind==='ideal'?trial(opts,'direct','brake'):sensed(opts,kind);
      const d=firstDiff(base,rows);
      if(d){
        assert(opts.taps.length===2&&d.tick>=opts.taps[1]);
        assert.deepEqual(base.slice(0,d.tick),rows.slice(0,d.tick));
      }else assert.deepEqual(base,rows);
      rec[kind]={...score(rows),marks,first:d?{tick:d.tick,old:d.old.wheels,new:d.changed.wheels}:null};
    }
    return rec;
  }finally{RollingBall.prototype.step=roll;}
}
function batch(dev){
  const records=[];
  for(const group of dev?['hungry','blocked']:['hungry','blocked','fed','tired','quiet','single']){
    const a=[];
    for(const seed of [1,2,3])for(const floor of ['nominal','slick'])
    for(const gap of dev?[45,49]:group==='hungry'?[43,48,49]:[49])
    for(let i=0;i<(dev?2:group==='hungry'?8:group==='single'||group==='quiet'?1:4);i++){
      const opts={seed,floor,angle:Math.PI*2*(i+(dev?.44:.23))/(dev?2:8),world:(dev?85400:86400)+i,
        mode:['fed','tired'].includes(group)?group:'hungry',strength:.24,length:245,
        taps:group==='quiet'?[]:group==='single'?[105]:[105,105+gap]};
      a.push(match(opts,group));
    }
    console.log(group,a.length,...['base','ideal','cmd','acc'].map(k=>[k,a.filter(r=>r[k].correct).length,a.filter(r=>r[k].first).length,a.filter(r=>r.base.correct&&!r[k].correct).length]));
    records.push(...a);
  }
  return records;
}
if(require.main===module)fs.writeFileSync(process.argv[2],JSON.stringify(batch(process.argv[3]==='dev')),{flag:'wx'});
module.exports={match,Brake};
