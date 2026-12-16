import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {writeFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {gzipSync} from 'node:zlib';

// Run against the checkout containing the direct BOLT socket school.
const root=resolve(process.argv[2]??'.');
const load=p=>import(pathToFileURL(join(root,p)).href);
const [{default:twin},{default:sensors},{default:motors},{default:models},{Runner},
  {centerMotor},{randomStream},{VelocitySockets}]=await Promise.all([
  'docs/bolt/twin.js','docs/bolt/sensors.js','docs/bolt/motor-volume.js',
  'docs/bolt/motor-volume-weights.js','docs/bolt/recall/course.js','docs/bolt/recall/center-motor.js',
  'docs/bolt/recall/experience.js','sphero/velocity-motor-sockets.mjs'].map(load));
const weights=centerMotor(models.find(v=>v.seed===11&&v.recurrent&&v.relief));
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const fingerprint=digest(weights),ports={...twin,...sensors,...motors,weights};
const dt=twin.dt,initial={slowTime:.07,fastTime:.07,slowGain:.25,fastGain:.25};
const bound=(v,a,b)=>Math.max(a,Math.min(b,v));
const point=r=>[.16+1.68*r(),.16+1.18*r()];
const predicted=(p,e)=>p.slowTime*(1-e.mix)+p.fastTime*e.mix;

function passage(tap,policy){
  const r=new Runner(ports,true),tape=[];
  function connect(){
    const sockets=new VelocitySockets(weights.centerField,'sparseDirection',0,policy);
    const motor=r.recall.motor,step=motor.step.bind(motor),capture=r.rig.capture.bind(r.rig);
    let sample;
    r.rig.capture=b=>{const packets=capture(b);sample=packets.find(p=>p.sensor==='accelerometer');return packets;};
    motor.step=(pose,goal,prev)=>{
      tape.push([Math.hypot(pose.pos[0]-tap[0],pose.pos[1]-tap[1]),Math.hypot(...pose.velocity)]);
      sockets.sense(pose,sample);return sockets.step(motor,step,pose,goal,prev);
    };
  }
  connect();
  let entered=false,left=false;
  for(let n=0;n<750&&!r.index;n++){
    const d=Math.hypot(r.ball.pos[0]-tap[0],r.ball.pos[1]-tap[1]);
    if(d<=.10)entered=true;
    if(entered&&d>.10)left=true;
    const recall=r.recall;r.step([tap]);if(r.recall!==recall)connect();
  }
  // Drain the already acquired tracking observations after the terminal tick.
  for(const obs of r.observations)tape.push([Math.hypot(obs.pos[0]-tap[0],obs.pos[1]-tap[1]),Math.hypot(...obs.velocity)]);
  const start=tape.findIndex(([d])=>d<=.10);
  let event=null;
  if(start>=0)for(let t=start+1;t<tape.length;t++){
    if(tape[t][0]<=.04||tape[t][0]>tape[t-1][0]+1e-5){
      event=Object.freeze({mix:Math.min(1,tape[start][1]/.45),time:(t-start)*dt});break;
    }
  }
  return Object.freeze({event,hash:digest(tape),hit:r.index,first:Number(r.index&&!left),
    seconds:r.time,receipt:r.index*Math.exp(-r.time/4)*(.5+.5*Number(!left))});
}
function observe(p,pair,key,selected){
  // Sensory coincidence updates time. Desire labels only the arrival receipt.
  for(const {event} of pair)if(event){
    const err=event.time-predicted(p,event);
    p.slowTime=bound(p.slowTime+.08*(1-event.mix)*err,.02,.65);
    p.fastTime=bound(p.fastTime+.08*event.mix*err,.02,.65);
  }
  const advantage=selected*(pair[1].receipt-pair[0].receipt);
  p[key]=bound(p[key]+.22*Math.tanh(5*advantage),.02,2);
}
function school(seed){
  const rng=randomStream(seed),contexts=Array.from({length:4},()=>({...initial})),log=[];
  for(let n=0;n<96;n++){
    const tap=point(rng),key=n%2?'fastGain':'slowGain',p=contexts[0];
    const pair=[-1,1].map(sign=>passage(tap,{...p,[key]:bound(p[key]+sign*.18,.01,2.2)}));
    [1,0,0,1].forEach((want,i)=>observe(contexts[i],pair,key,want));
    log.push(pair);
  }
  const [wanted,incidental,swappedFirst,swappedSecond]=contexts;
  assert.deepEqual(wanted,swappedSecond);assert.deepEqual(incidental,swappedFirst);
  assert.equal(wanted.slowTime,incidental.slowTime);assert.equal(wanted.fastTime,incidental.fastTime);
  const observed=log.flat().filter(r=>r.event).map(r=>r.event.time).sort((a,b)=>a-b);
  return {seed,wanted,incidental,log,constant:observed[Math.floor(observed.length/2)]};
}
const schools=[11,23,47].map(school),rng=randomStream(654723);
const exam=Array.from({length:96},()=>point(rng));
const original=exam.map(t=>passage(t,initial));
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
for(const s of schools){
  const traces=original.filter(r=>r.event);
  const mae=p=>1000*mean(traces.map(({event})=>Math.abs(predicted(p,event)-event.time)));
  s.timing={n:traces.length,start:mae(initial),wanted:mae(s.wanted),incidental:mae(s.incidental),
    constant:mae({slowTime:s.constant,fastTime:s.constant})};
  s.exam={};
  for(const [name,p] of Object.entries({wanted:s.wanted,incidental:s.incidental})){
    const rows=exam.map(t=>passage(t,p));
    s.exam[name]={rows,first:rows.filter(r=>r.first).length,hits:rows.filter(r=>r.hit).length,
      time:mean(rows.map(r=>r.seconds)),receipt:mean(rows.map(r=>r.receipt))};
  }
  console.log(s.seed,JSON.stringify({wanted:s.wanted,timing:s.timing,live:Object.fromEntries(
    Object.entries(s.exam).map(([k,{rows,...stats}])=>[k,stats]))}));
}
assert.equal(digest(weights),fingerprint);
writeFileSync(new URL('./results/bolt-wanted-incidental.json.gz',import.meta.url),
  gzipSync(JSON.stringify({fingerprint,initial,exam,original,schools})));
