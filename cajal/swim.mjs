import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {develop} from '../volumes/cajal.mjs';
import mendel from '../mendel/kraken_glands.cjs';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const {nodes,plasticity}=mendel.read(json('kraken/results/glands-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);
const {groups,angle}=json(0);
function start(){
  sea.reset();
  const a=Math.cos(angle), b=Math.sin(angle);
  if(angle)sea.food.forEach(([x,z],i)=>sea.place(i,[x*a-z*b,z*a+x*b]));
}
start();
const opportunities=Array(256).fill(0);
const address=bits=>bits.reduce((x,b)=>2*x+b.probe(),0);
const credit=(bits,span,reward)=>bits.forEach(b=>{b.report(span); b.finish(reward);});
function observer({seed,boards}){
  let r=seed;
  const draw=n=>Math.floor(n*((r=(Math.imul(1664525,r)+1013904223)>>>0)/4294967296));
  const map=Array.from({length:256},(_,i)=>i);
  for(let i=255;i>0;i--){const j=draw(i+1);[map[i],map[j]]=[map[j],map[i]];}
  let live=boards.map(b=>develop(b)), frozen=boards.map(b=>develop(b));
  const rows=[];
  let picks;
  return {seed,map,rows,
    choose(){picks=[map[address(live)],map[address(frozen)],draw(256)];},
    observe(spans,t){
      const x=spans[picks[0]], y=spans[picks[1]];
      credit(live,x,Number(t<180&&x>.25));
      credit(frozen,y,0);
      rows.push(picks.map(i=>[i,spans[i]]));
      if(t===179){
        const saved=live.map(b=>b.save());
        live=boards.map((b,i)=>develop(b,structuredClone(saved[i])));
        assert.deepEqual(live.map(b=>b.save()),saved);
      }
    }};
}
const viewers=groups.map(observer), frames=[], world=[];
for(let t=0;t<280;t++){
  if(t<240)viewers.forEach(v=>v.choose());
  const slice=[];
  for(let i=0;i<10;i++){
    sea.step();
    slice.push(sea.brain.lobes.flatMap(l=>l.history[0]));
  }
  frames.push(...slice);
  const spans=slice[0].map((_,i)=>{
    const a=slice.map(s=>s[i]); return Math.max(...a)-Math.min(...a);
  });
  if(t<180)spans.forEach((s,i)=>{opportunities[i]+=Number(s>.25);});
  if(t<240)viewers.forEach(v=>v.observe(spans,t));
  world.push([spans.filter(x=>x>.25).length,...sea.center,sea.meals]);
}
const final=digest(sea.save());
start();
for(let i=0;i<frames.length;i++)sea.step();
assert.equal(digest(sea.save()),final);
sea.close();
assert.equal(attempts,0);
const evidence=viewers.map(v=>{
  const counts=Array(256).fill(0);
  for(const row of v.rows.slice(180))counts[row[0][0]]++;
  const top=counts.indexOf(Math.max(...counts));
  return {...v,top,trace:frames.slice(2400).map(f=>f[top])};
});
// Audit all cells only after the experiment. No feedback from this analysis.
const peaks=opportunities.map((_,i)=>{
  const x=frames.slice(2400).map(f=>f[i]);
  let best=[0,-2];
  for(let k=3;k<=100;k++){
    let a=0,b=0,aa=0,bb=0,ab=0,n=x.length-k;
    for(let j=0;j<n;j++){
      const u=x[j],v=x[j+k]; a+=u;b+=v;aa+=u*u;bb+=v*v;ab+=u*v;
    }
    const r=(ab-a*b/n)/Math.sqrt((aa-a*a/n)*(bb-b*b/n));
    if(r>best[1])best=[k,r];
  }
  return best;
});
process.stdout.write(JSON.stringify({angle,final,world,evidence,opportunities,peaks}));
