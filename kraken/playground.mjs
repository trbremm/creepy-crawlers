import {readFileSync,writeFileSync,mkdirSync,openSync,writeSync,closeSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {grow,save,restore,phases} from '../docs/kraken/lagoon.mjs';
import mendel from '../mendel/kraken_questions.cjs';
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')};
const scratch=process.argv[2],dest=process.argv[3]==='4'?scratch:'kraken/results/playground-v1';
mkdirSync(scratch,{recursive:true});mkdirSync(dest,{recursive:true});
const genome=JSON.parse(readFileSync('kraken/results/interference-v1/genome.json'));
genome.version=Number(process.argv[3]??5);
const seed=JSON.parse(readFileSync('docs/kraken/lagoon-birth.json'));
Object.assign(seed,mendel.read(genome));
writeFileSync(dest+'/genome.json',JSON.stringify(genome,null,2)+'\n');
const sea=grow(await load(),seed);
sea.brain.lobes=structuredClone(seed.joined);
const file=openSync(scratch+'/frames.jsonl','w');
const head=()=>sea.brain.lobes[0].regulator;
const events=[],water=[0,0],path=[];
let mark,peak=0,dist=0;
for(let t=1;t<=1750;t++){
  const before=sea.center;
  sea.step();
  assert.equal(sea.t,t);assert.equal(sea.cmd.jet,0);
  const h=head(),w=sea.environment;
  dist+=Math.hypot(...sea.center.map((v,k)=>v-before[k]));
  if(h.writing&&h.remaining===7){
    events.push([t,h.sector]);
    if(!mark)mark=save(sea);
  }
  peak=Math.max(peak,h.risk??0);
  water.forEach((v,k)=>water[k]+=.02*w.current[k]);
  if(t%350===0){path.push(sea.center);console.log(t,sea.center,events.length,peak)}
  if(t%2)continue;
  const {eye,nose,chemical,touch}=sea.last,{suck,torque}=sea.cmd;
  const {linked,plume,dwell,light,current,scentDrops}=w;
  const lobes=sea.brain.lobes.map(({field,odor,mantle,tree})=>({field,odor:{bulb:odor.bulb},mantle:[mantle[0]],tree:tree.map(b=>({p:b.p,bud:!!b.bud}))}));
  const row={t,water,phase:phases[w.phase],center:sea.center,arms:sea.arms,d:{qpos:[0,0,sea.d.qpos[2]]},
    environment:{linked,plume:Array.from(plume,v=>Math.round(v*1e5)/1e5),dwell,light,current,scentDrops,objects:w.points(sea)},
    brain:{lobes},last:{eye,nose,chemical,touch},cmd:{torque,suck},writing:h.writing,episodes:h.episodes,meals:sea.meals};
  writeSync(file,JSON.stringify(row)+'\n');
}
closeSync(file);
const summary={ticks:sea.t,seconds:sea.t/50,frames:sea.t/2,fps:25,events,peak,dist,path,meals:sea.meals};
if(mark){
  const run=hold=>{
    restore(sea,mark);sea.brain.cut.holdHead=hold;
    return Array.from({length:24},()=>{
      sea.step();
      return {commands:sea.cmd.torque.flat(),forecast:sea.brain.lobes.flatMap(l=>l.learn.map(p=>p.forecast)),settings:head().settings};
    });
  };
  const a=run(false),b=run(true);
  assert.deepEqual(run(false),a);
  for(const key of ['commands','forecast','settings'])
    summary[key]=Math.max(...a.map((v,t)=>Math.hypot(...v[key].map((x,i)=>x-b[t][key][i]))));
  summary.restart=true;
}
if(genome.version===5)assert.ok(mark&&summary.commands>0&&summary.forecast>0);
writeFileSync(dest+'/run.json',JSON.stringify(summary,null,2)+'\n');
console.log(summary);sea.close();
