import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {Disk} from './shear-disk.mjs';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import {randomStream} from '../docs/bolt/recall/experience.js';

const dt=twin.dt,lag=3,end=26;
const kinds=['cruise','brake','turn','stop','side'];
function fixture(seed,kind){
  const rand=randomStream(seed),b=new twin.RollingBall(),rig=new sensors.SensorRig({noisy:true,seed});
  b.pos=[.8,.75];b.th=0;
  const power=90+90*rand(),event=5+Math.floor(rand()*7),side=rand()<.5?-1:1;
  for(let n=0;n<28;n++){rig.capture(b);b.step(power,power);}
  // Fixed initial tracking frame. Gyro supplies heading changes at sample time.
  const truth=[],samples=[],gyros=[];
  for(let t=0;t<=end+lag;t++){
    if(t===event){
      if(kind==='stop'){b.velocity=[0,0];b.rim=[0,0];b.motors=[0,0];b.yawRate=0;}
      if(kind==='side'){b.velocity[1]+=.31*side;b.rim[1]+=.31*side;}
    }
    truth.push({pos:b.pos.slice(),v:b.velocity.slice(),th:b.th});
    for(const p of rig.capture(b)){
      const sample=p.tick-28;
      if(sample<0)continue;
      if(p.sensor==='gyro')gyros[sample]=p.values.yaw*Math.PI/180;
      if(p.sensor==='accelerometer')samples[sample]=[p.values.y,p.values.x].map(a=>a*9.80665*dt);
    }
    let cmd=[power,power];
    if(t>=event){
      if(kind==='brake')cmd=[-100,-100];
      if(kind==='turn')cmd=[170,-60];
      if(kind==='stop')cmd=[0,0];
    }
    b.step(...cmd);
    assert.ok(!b.hitWall);
  }
  return {truth,samples,gyros,event};
}
// Advance one material marker. The signed impulse shifts the receiving
// socket in velocity space. Overlap keeps a continuation on its old lane;
// unmatched activity takes the shifted lane. Their centroid is the next
// velocity. This is the first-moment reduction of the two local writes.
function transport(v,dv,width,mode){
  const overlap=dv.reduce((w,x)=>w*Math.max(0,1-Math.abs(x)/width),1);
  const fraction=mode==='overlap'?1-overlap:mode==='inertial'?1:0;
  return {v:v.map((x,i)=>x+fraction*dv[i]),overlap};
}
function run(f,width,mode){
  const {truth,samples,gyros,event}=f;
  let pos=truth[0].pos.slice(),v=truth[0].v.slice(),heading=truth[0].th;
  const lanes=mode==='field'?new Disk(.025,1.5):null;
  let field=lanes?.patch(...v),sharedAtEvent=null;
  let sum=0,count=0,broken=false,eventOverlap=null,after=0,afterN=0;
  for(let t=lag+1;t<=end+lag;t++){
    const s=t-lag;
    // Tracking packets are intentionally sparse; the IMU remains available.
    if(s===18){
      pos=truth[s].pos.slice();v=truth[s].v.slice();heading=truth[s].th;broken=false;
      if(lanes)field=lanes.patch(...v);
    }else{
      heading+=gyros[s]*dt;
      const [forward,right]=samples[s],c=Math.cos(heading),h=Math.sin(heading);
      const dv=[c*forward-h*right,h*forward+c*right];
      const next=transport(v,dv,width,mode);
      if(s===event)eventOverlap=next.overlap;
      if(mode==='switch' && Math.hypot(...dv)>width)broken=true;
      if(lanes){
        const moved=lanes.transfer(field,...dv);
        if(s===event){
          sharedAtEvent=0;
          for(const [k,mass] of moved)sharedAtEvent+=Math.min(mass,field.get(k)??0);
        }
        field=moved;
        const read=lanes.read(field);
        assert.ok(read.m>0.99999);
        v=[read.x,read.y];
      }else v=broken?[0,0]:next.v;
      pos=pos.map((x,i)=>x+dt*v[i]);
    }
    const estimate=pos.map((x,i)=>x+lag*dt*v[i]);
    const e=Math.hypot(...estimate.map((x,i)=>x-truth[t].pos[i]));
    sum+=e*e;count++;
    if(t>=event+lag && t<18+lag){after+=e*e;afterN++;}
  }
  return {sum,count,after,afterN,eventOverlap,sharedAtEvent};
}
const nominal=[];
for(let seed=0;seed<48;seed++)for(const kind of kinds.slice(0,3)){
  const f=fixture(seed+13021,kind);
  for(const dv of f.samples.slice(1,end+1))nominal.push(Math.hypot(...dv));
}
nominal.sort((a,b)=>a-b);
const width=nominal[Math.floor(nominal.length*.995)];
const result={width,rows:[]};
for(const kind of kinds){
  const fixtures=Array.from({length:64},(_,i)=>fixture(918211+i,kind));
  for(const mode of ['unbroken','switch','overlap','inertial','field']){
    const rows=fixtures.map(f=>run(f,width,mode)),sum=k=>rows.reduce((s,r)=>s+r[k],0);
    const row={kind,mode,rmseCm:100*Math.sqrt(sum('sum')/sum('count')),
      postCm:100*Math.sqrt(sum('after')/sum('afterN')),oldLaneAtEvent:sum('eventOverlap')/rows.length,fieldSharedAtEvent:mode==='field'?sum('sharedAtEvent')/rows.length:null};
    result.rows.push(row);
  }
}
writeFileSync(new URL('./results/bolt-discontinuity.json',import.meta.url),JSON.stringify(result,null,2));
console.log('width',width);
for(const kind of kinds)console.log(kind,result.rows.filter(r=>r.kind===kind).map(r=>[r.mode,r.rmseCm.toFixed(2),r.postCm.toFixed(2),r.oldLaneAtEvent.toFixed(2)]));
