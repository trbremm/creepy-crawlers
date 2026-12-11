/** Supervised local recall school. Only the two sockets' shared matcher is trainable. */
import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { pathToFileURL } from 'node:url';
import plant from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume-weights.js';
import { acquire, episode, response, curvedSockets, fork } from './check-tree-memory.mjs';

const seeds = [11,29,47], floors = ['nominal','slick'];
const units = 8, head = units*4, gate = head+units+1, size = gate+2;
const sigmoid = x => 1/(1+Math.exp(-x));
function rng(seed) {
  let s = seed;
  return () => { s=(Math.imul(s,1664525)+1013904223)>>>0; return (s+0.5)/2**32; };
}

function dataset(seed, records, held) {
  const rand = rng(seed);
  const pool = floors.map((f,i) => Array.from({length:160},(_,j) =>
    episode(f,seed*401+j*3+i,held ? 140+Math.round(rand()*40) : 144+Math.round(rand()*32)).cue));
  return Array.from({length:held?120:320},(_,id) => {
    const offset=(rand()-0.5)*1.2;
    const keys=records.map(r=>r.cue+offset);
    const order=id%2;
    if(order) keys.reverse();
    const first=Math.floor(rand()*2), second=1-first;
    const frames=[];
    function append(floor,count,present) {
      for(let j=0;j<count;j++) frames.push({
        cue:present ? pool[floor][Math.floor(rand()*pool[floor].length)]+offset : null,
        label:floor===null ? null : floor^order
      });
    }
    append(null,2,false);
    append(first,(held?4:2)+Math.floor(rand()*5),true);
    append(first,held?2:1+Math.floor(rand()*4),false);
    const onset=frames.length;
    append(second,2,true);
    append(second,held?6:1+Math.floor(rand()*4),false);
    return {id,keys,order,first,second,onset,frames};
  });
}

// One trainable update gate and a tanh network per socket. Both sockets share
// all coefficients. The current-only control uses the same update with zero
// previous state; no distances or similarity features are supplied.
function step(w,key,cue,previous) {
  const present=Number(cue!==null), value=cue??0;
  let proposal=w[head+units];
  const hidden=[];
  for(let i=0;i<units;i++) {
    const a=4*i;
    const u=Math.tanh(w[a]*key+w[a+1]*value+w[a+2]*present+w[a+3]);
    hidden.push(u); proposal+=u*w[head+i];
  }
  const update=sigmoid(w[gate]+w[gate+1]*present);
  return {state:previous+update*(proposal-previous),previous,hidden,update,proposal,value,present};
}

function train(data,seed,temporal) {
  const rand=rng(seed);
  const w=Array.from({length:size},()=>rand()-0.5), m=new Float64Array(size), v=new Float64Array(size);
  for(let t=1;t<=4500;t++) {
    const item=data[Math.floor(rand()*data.length)];
    const grad=new Float64Array(size);
    for(let b=0;b<2;b++) {
      const tape=[];
      for(const f of item.frames) {
        const previous=temporal ? tape.at(-1)?.state??0 : 0;
        tape.push(step(w,item.keys[b],f.cue,previous));
      }
      let carry=0;
      for(let j=tape.length-1;j>=0;j--) {
        const r=tape[j], target=item.frames[j].label;
        const ds=carry+sigmoid(r.state)-(target===null ? 0.5 : Number(target===b));
        const dv=ds*r.update, dg=ds*(r.proposal-r.previous)*r.update*(1-r.update);
        grad[gate]+=dg; grad[gate+1]+=dg*r.present; grad[head+units]+=dv;
        for(let i=0;i<units;i++) {
          const u=r.hidden[i], a=i*4, dz=dv*w[head+i]*(1-u*u);
          grad[head+i]+=dv*u;
          grad[a]+=dz*item.keys[b]; grad[a+1]+=dz*r.value;
          grad[a+2]+=dz*r.present; grad[a+3]+=dz;
        }
        carry=temporal ? ds*(1-r.update) : 0;
      }
    }
    for(let k=0;k<size;k++) {
      const g=grad[k]/(2*item.frames.length);
      m[k]=0.9*m[k]+0.1*g; v[k]=0.999*v[k]+0.001*g*g;
      w[k]-=0.015*(m[k]/(1-0.9**t))/(Math.sqrt(v[k]/(1-0.999**t))+1e-8);
    }
  }
  return w;
}

function reader(w,router,keys,mode) {
  const sockets=curvedSockets(router), exact=fork(router), state=[0,0];
  return cue=>{
    if(mode==='gaussian') return exact(keys.map(cue=>({cue})),cue);
    const matches=keys.map((key,i)=>{
      state[i]=step(w,key,cue,mode==='temporal'?state[i]:0).state;
      return sigmoid(state[i]);
    });
    return sockets(matches);
  };
}
const share=(a,i)=>a[i]/(a[0]+a[1]);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);

function exam(w,mode,router,records,model,data) {
  const rows=data.map(item=>{
    const {keys,onset,frames}=item;
    const read=reader(w,router,keys,mode), mirror=reader(w,router,keys.slice().reverse(),mode);
    const trace=frames.map(({cue})=>{
      const a=read(cue);
      assert.deepEqual(mirror(cue),a.slice().reverse());
      return a;
    });
    const target=frames.at(-1).label;
    const confidence=trace.map(a=>share(a,target));
    const witness = [frames[2].cue,frames[onset].cue].map(cue=>{
      const replay=reader(w,router,keys,mode);
      replay(cue);
      let a;
      for(let j=0;j<6;j++) a=replay(null);
      return share(a,target);
    });
    const prior=1-confidence[onset-1]>=0.75;
    const first=confidence.slice(onset,onset+2).findIndex(p=>p>=0.75);
    const switched=prior && first!==-1 && confidence[onset+1]>=0.75;
    const retained=confidence.slice(onset+2).every(p=>p>=0.75);
    const outcomes=records.map(r=>r.outcome);
    if(item.order) outcomes.reverse();
    const body={velocity:[0.18,0]};
    const stages=trace.map(activity=>({activity,ticks:1}));
    const readMotor=(o,post) => response(model,body,stages.map((s,i)=>i<onset
      ? {...s,outcomes} : {...s,...(post?{activity:post}:{})}),o).power;
    const ideal=[0,0];ideal[target]=1;
    const old=ideal.slice().reverse();
    const normal=readMotor(outcomes), swapped=readMotor(outcomes.slice().reverse());
    const correct=readMotor(outcomes,ideal), stale=readMotor(outcomes,old);
    return {id:item.id,target,onset,prior,switched,retained,witness,first: first<0?null:first+1,
      neutral:trace.slice(0,2).every(a=>Math.abs(share(a,0)-0.5)<=0.10),
      trace,normal,swapped,correct,stale,motorCorrect:dist(normal,correct)<dist(normal,stale),
      swapFollows:dist(swapped,stale)<dist(swapped,correct)};
  });
  const count=fn=>rows.filter(fn).length;
  return {summary:{n:rows.length,neutral:count(r=>r.neutral),prior:count(r=>r.prior),
    switched:count(r=>r.switched),retained:count(r=>r.retained),both:count(r=>r.switched&&r.retained),
    firstSample:count(r=>r.prior&&r.first===1),freshCorrect:count(r=>share(r.trace[r.onset+1],r.target)>=0.75),
    witness:count(r=>r.witness[0]<=0.25&&r.witness[1]>=0.75),motorCorrect:count(r=>r.motorCorrect),
    swapFollows:count(r=>r.swapFollows)},rows};
}

function transfer(w,mode,router,records,seed) {
  const rows=[];
  for(const initial of [0,1]) for(let id=0;id<24;id++) {
    const b=new plant.RollingBall(plant.floors[floors[initial]]);
    b.th=0;b.pos=[0.35,0.75];
    const rig=new sensors.SensorRig({noisy:true,seed:700000+seed*79+id});
    const read=reader(w,router,records.map(r=>r.cue),mode);
    const change=17+id%8, power=144+(id%9)*4;
    const sampled=[];
    for(let t=0;t<change+18;t++) {
      const p=rig.capture(b).find(p=>p.sensor==='accelerometer');
      // Observe a comparable launch window; score only samples acquired after
      // the switched floor has affected a physics step. Never reset at change.
      if(p && p.tick>=12) sampled.push({tick:p.tick,delivered:t,accel:p.values.y*9.80665,p:share(read(p.values.y*9.80665),1-initial)});
      if(t===change)b.floor=plant.floors[floors[1-initial]];
      b.step(power,power);
    }
    const before=sampled.find(r=>r.tick===change);
    const after=sampled.filter(r=>r.tick>change);
    rows.push({initial,id,change,prior:before.p<=0.25,firstTwo:after[1].p>=0.75,
      late:after.at(-1).p>=0.75,trace:sampled});
  }
  return {summary:[0,1].map(initial=>{
    const rs=rows.filter(r=>r.initial===initial);
    return {from:floors[initial],n:rs.length,prior:rs.filter(r=>r.prior).length,
      switch:rs.filter(r=>r.prior&&r.firstTwo).length,late:rs.filter(r=>r.late).length};
  }),rows};
}

export function school() {
  const runs=[];
  for(const [i,seed] of seeds.entries()) {
    const router=i+1,records=acquire(1200+router*79),model=motors.find(m=>m.recurrent&&m.relief&&m.seed===seed);
    const training=dataset(2000+seed,records,false), held=dataset(9000+seed,records,true);
    for(const mode of ['temporal','current','gaussian']) {
      const weights=mode==='gaussian'?null:train(training,seed,mode==='temporal');
      runs.push({seed,router,mode,weights,exam:exam(weights,mode,router,records,model,held),
        transfer:transfer(weights,mode,router,records,seed)});
    }
  }
  return runs;
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const runs=school();
  if(process.argv[2]) writeFileSync(process.argv[2],gzipSync(JSON.stringify(runs)),{flag:'wx'});
  console.log(JSON.stringify(runs.map(r=>({seed:r.seed,mode:r.mode,...r.exam.summary,transfer:r.transfer.summary})),null,2));
}
