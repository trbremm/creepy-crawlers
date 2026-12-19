// Passive recorder and counterfactual forks. Run from repository root.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {Socket} from 'node:net';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex,angles} from '../docs/kraken/free.js';
import mendel from '../mendel/kraken_ring.cjs';
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')};
const json=p=>JSON.parse(readFileSync(p));
const out=process.argv[2],seed=Number(process.argv[3]||11);
mkdirSync(out,{recursive:true});
const ghost=process.argv[4]==='ghost';
const original=process.argv[4]==='original';
const genome={version:1,parent:{...json('kraken/results/rhythm-v1/genome.json'),seed},rate:.65,returnGain:1,ringGain:.9};
assert.throws(()=>mendel.read({...genome,target:3}));
const {nodes,plasticity:g}=mendel.read(genome);
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
sea.drive='arms';
const sectors=g.ring.sectors;
const diff=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
const field=(l,key)=>sectors.map(a=>l[0].field[a[key]]);
const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
if(process.argv[4]==='restart'){
  sea.restore(json(out+'/birth.json'));
  const commands=Array.from({length:60},()=>{sea.step();return sea.cmd.torque});
  assert.equal(hash(commands),json(out+'/evidence.json').restart);
  sea.close();
  console.log('Cold replay matched',seed);
  process.exit(0);
}
const frames=[],stages=[],tape=[];
function frame(){
  const l=sea.brain.lobes;
  return {arms:sea.arms,center:sea.center,yaw:sea.d.qpos[2],food:sea.food,
    touch:sea.last.touch,up:field(l,'up'),ring:field(l,'ring'),focus:field(l,'focus'),
    memory:field(l,'memory'),light:field(l,'down'),torque:sea.cmd.torque};
}
// Staged innervation. All physical limbs remain attached throughout.
// Inactive cords are replaced with a fresh sibling at birth.
const newborn=structuredClone(sea.brain.lobes);
for(const [stage,n] of [1,2,4,8].entries()){
  const b=sea.brain,base=Cortex.prototype.step;
  b.step=function(s){
    const touch=s.touch.map((v,i)=>i<n?v:v.map(()=>0));
    const cmd=base.call(this,{...s,touch});
    for(let i=n;i<8;i++){
      cmd.torque[i].fill(0);cmd.suck[i].fill(0);
    }
    return cmd;
  };
  // Only the nursery is reset between stages. Adult starts in a fresh world.
  const saved=sea.save();
  sea.reset();sea.brain.lobes=saved.lobes;
  for(let i=stage?n/2:0;i<8;i++)sea.brain.lobes[i]=structuredClone(newborn[i]);
  sea.brain.step=b.step;
  const offset=(seed%7-3)*.035;
  angles.forEach((a,i)=>{
    const theta=a+(original?offset+(i%2?.13:-.09):offset*.35+(i%2?.19:-.16)),r=1.17+.17*((i*3+stage)%4);
    sea.place(i,[r*Math.cos(theta),r*Math.sin(theta)]);
  });
  sea.mj.mj_forward(sea.m,sea.d);
  if(!original)assert.equal(sea.d.ncon,0);
  const hits=angles.map(()=>0);
  let start,source,at;
  for(let t=0;t<(n===8?500:100);t++){
    const candidate=n===8&&!start&&ghost&&t>0?sea.brain.lobes.findIndex((l,k)=>
      !frames[t-1].touch[k].some(Boolean)&&Math.abs(Math.tanh(l.learn.slice(0,8).reduce((a,p)=>a+p.forecast,0)))>.05):-1;
    const pre=n===8&&!start&&(!ghost||candidate>=0)?sea.save():null;
    sea.step();assert.equal(sea.cmd.jet,0);
    sea.last.touch.forEach((row,i)=>{if(i<n&&row.some(Boolean))hits[i]++});
    if(n===8){
      frames.push(frame());
      const i=sea.last.touch.findIndex((row,k)=>ghost?
        t>0&&!row.some(Boolean)&&!frames[t-1].touch[k].some(Boolean)&&Math.abs(frames[t].up[k])>.05:
        row.some(Boolean)&&(original||t>0));
      if(!start&&i>=0){source=i;at=t;start=pre}
      if(start&&t-at<60)tape.push(structuredClone(sea.last));
    }
  }
  stages.push({n,hits,memory:field(sea.brain.lobes,'memory'),
    armOneLearning:Math.hypot(...sea.brain.lobes[0].learn.flatMap(p=>p.weights))});
  if(n===8){
    if(!start||tape.length<60){
      assert(ghost);writeFileSync(out+'/evidence.json',JSON.stringify({seed,at,missing:true})+'\n');
      console.log(seed,'no complete event',at);break;
    }
    writeFileSync(out+'/birth.json',JSON.stringify(start));
    writeFileSync(out+'/frames.json',JSON.stringify(frames));
    const pair={};
    for(const mode of ['both','ringOnly','centralOnly','neither','erase','live','second','liveErase','persist','livePersist']){
      const runs=[false,true].map(muted=>{
        sea.restore(start);
        const brain=sea.brain;
        brain.cut={noRing:['centralOnly','neither'].includes(mode),
          noReturn:['ringOnly','neither'].includes(mode)};
        if(muted&&['erase','liveErase'].includes(mode))for(const a of sectors)brain.lobes[0].field[a.memory]=0;
        return tape.map((s,t)=>{
          brain.cut.persistUp=['persist','livePersist'].includes(mode)&&muted&&t===0?source:-1;
          brain.cut.muteUp=!['erase','liveErase','persist','livePersist'].includes(mode)&&muted&&t===(mode==='second'?1:0)?source:-1;
          if(mode.startsWith('live'))sea.step();
          const cmd=mode.startsWith('live')?sea.cmd:brain.step(s);
          return {torque:cmd.torque,focus:field(brain.lobes,'focus'),tip:sea.arms.map(a=>a[8])};
        });
      });
      const differences=runs[0].map((v,t)=>{
        const w=runs[1][t];
        return {motor:v.torque.map((u,i)=>diff(u,w.torque[i])),focus:diff(v.focus,w.focus),
          tip:Math.max(...v.tip.map((p,i)=>Math.hypot(p[0]-w.tip[i][0],p[1]-w.tip[i][1])))};
      });
      const first=threshold=>angles.map((_,i)=>differences.findIndex(x=>x.motor[i]>threshold));
      pair[mode]={first:first(1e-10),visible:first(.001),peak:Math.max(...differences.flatMap(x=>x.motor)),
        tip:Math.max(...differences.map(x=>x.tip)),trace:differences.slice(0,12)};
      if(mode.startsWith('live')){
        assert.deepEqual(runs[0].map(v=>v.torque),frames.slice(at,at+60).map(f=>f.torque));
        writeFileSync(out+'/'+mode+'.json',JSON.stringify(runs));
      }
    }
    assert.equal(pair.neither.peak,0);
    if(ghost){
      assert.deepEqual(pair.persist,pair.both);
      assert.deepEqual(pair.livePersist,pair.live);
    }
    const report={history:frames.slice(Math.max(0,at-8),at+2).map(f=>[f.touch[source].join(''),f.up[source]]),initialUp:frames.slice(at,at+2).map(f=>f.up[source]),initialTouch:frames.slice(at,at+2).map(f=>f.touch[source]),seed,stages,at,source,pair,restart:hash(frames.slice(at,at+60).map(f=>f.torque))};
    writeFileSync(out+'/evidence.json',JSON.stringify(report,null,2)+'\n');
    console.log(seed,at,source,stages.map(s=>s.hits.join(' ')),Object.fromEntries(Object.entries(pair).map(([k,v])=>[k,[v.first.join(' '),v.peak,v.tip]])));
  }
}
sea.close();
