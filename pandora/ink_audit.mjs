import {readFileSync,createReadStream} from 'node:fs';
import {createInterface} from 'node:readline';
import {pair} from '../volumes/hemispheres.mjs';
import assert from 'node:assert/strict';

const {board,practice}=JSON.parse(readFileSync(0,'utf8'));
const make=s=>pair(board,practice,{rebid:true,offset:true,reverse:true,express:true},s);
const brain=make();
const frames=[];
let sample;
for await(const line of createInterface({crlfDelay:Infinity,input:createReadStream(process.argv[2])})){
  const r=JSON.parse(line);
  if(r.event==='session')assert.equal(r.protocol,'compass-cord-1-reverse');
  if(r.event==='sample')sample=r.sample;
  if(r.event==='command')frames.push({sample,cmd:r.requested});
}
const delta=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))*180/Math.PI;
const lights=c=>c.mind.ink.rgb.filter((_,k)=>sample.light.panel||k<3||k===5);
const result={};
let queries=0,asks=0;
function add(name,value){result[name]=(result[name]??0)+Number(value);}
for(let i=0;i<frames.length;i++){
  const f=frames[i],next=frames[i+1];
  sample=f.sample;
  const peer=next?.cmd.mind.vote&&sample.light.peer&&queries++%10===0;
  const recall=f.cmd.mind.action==='ask'&&asks++%5===0;
  const saved=(peer||recall)&&brain.save();
  const c=brain.step(sample);
  assert.equal(c.mind.action,f.cmd.mind.action);
  assert.ok(delta(c.heading,f.cmd.heading)<1e-6);
  for(const k of ['line','color','rgb'])assert.deepEqual(c.mind.ink[k],f.cmd.mind.ink[k]);
  if(peer){
    const test=make(saved);
    const alt=test.step({...sample,light:{...sample.light,peer:null}});
    const a=lights(c),b=lights(alt);
    add('peerProbes',1);
    add('rgbChanged',a.some((v,j)=>v!==b[j]));
    add('meanChannelDelta',a.reduce((s,v,j)=>s+Math.abs(v-b[j]),0)/a.length);
    add('strokeChanged',sample.light.panel&&String(c.mind.ink.line)!==String(alt.mind.ink.line));
    add('nextChoiceChanged',test.step(next.sample).mind.action!==next.cmd.mind.action);
  }
  if(recall){
    for(const side of saved.brains)for(const cell of side.ears.cells)cell.conductance.fill(0);
    const alt=make(saved).step(sample);
    assert.equal(alt.mind.action,'ask');
    const d=delta(alt.heading,c.heading);
    add('recallProbes',1);add('over5',d>5);add('over30',d>30);add('angleSum',d);
  }
}
console.log(JSON.stringify({frames:frames.length,result,sides:brain.save().brains.map(b=>({
  lessons:b.ink.hand.lessons,updates:b.ink.memory.updates,visits:b.ears.cells.map(c=>c.visits)
}))}));
