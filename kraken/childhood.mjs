// Offline acquisition. No observer code or network in the control loop.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {gzipSync,gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
import mendel from '../mendel/kraken_childhood.cjs';
import {Garden,span,end} from './garden.mjs';
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')};
const [out,kind,job='life',variant='scent']=process.argv.slice(2);
assert(['rich','quiet','chaotic','fixed'].includes(kind));
mkdirSync(out,{recursive:true});
const save=(name,data)=>writeFileSync(out+'/'+kind+'-'+name+'.gz',gzipSync(JSON.stringify(data),{level:2}));
const get=name=>JSON.parse(gunzipSync(readFileSync(out+'/'+kind+'-'+name+'.gz')));
const json=p=>JSON.parse(readFileSync(p));
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const genome=json('kraken/results/childhood-v1/genome.json');
if(variant==='dry'){delete genome.scent;genome.version=1}
else assert.equal(variant,'scent');
assert.throws(()=>mendel.read({...genome,command:0}));
const {nodes,plasticity:g}=mendel.read(genome);
const world=new Garden(kind==='fixed'?'rich':kind);
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g,world);
sea.drive='arms';
function reset(){
  sea.reset();world.setup(sea);
  sea.brain.cut.noGrowth=kind==='fixed';
}
const snapshot=()=>({body:sea.save(),...(world.plume?{plume:world.plume}:{})});
function restore(snap){
  sea.restore(snap.body??snap);
  world.plume=snap.plume;
  sea.brain.cut.noGrowth=kind==='fixed';
}
function sample(){
  sea.step();
  assert.equal(sea.cmd.jet,0);
  assert(sea.center.every(Number.isFinite)&&sea.energy>0);
  const lobes=sea.brain.lobes,field=lobes[0].field;
  const data={...(world.plume?{nose:sea.last.nose,chemical:sea.last.chemical,bulb:lobes.map(l=>l.odor.bulb),
    dye:sea.t%5===1?world.plume.map(x=>Math.round(255*x/(.035+x))):undefined}:{}),t:sea.t,center:sea.center,yaw:sea.d.qpos[2],arms:sea.arms,food:sea.food,
    light:world.light,flow:world.current,linked:world.linked,stiff:world.stiff,
    suck:sea.cmd.suck,angles:sea.last.angle,speed:sea.last.speed,touch:sea.last.touch,energy:sea.energy,meals:sea.meals,torque:sea.cmd.torque,
    focus:g.ring.sectors.map(a=>field[a.focus]),ring:g.ring.sectors.map(a=>field[a.ring]),
    eye:sea.last.eye,up:g.ring.sectors.map(a=>field[a.up]),
    reward:sea.brain.reward.level,field,cord:lobes.map(l=>l.history[0]),
    mantle:lobes.map(l=>l.mantle.flat()),skin:lobes.map(l=>l.skin.map(v=>v[1])),
    nest:lobes.map(l=>l.tree.map(a=>[a.p,a.q,a.error,a.bud?.p??null])),
    births:lobes.map(l=>l.tree.reduce((a,x)=>a+x.births,0)),
    losses:lobes.map(l=>l.tree.reduce((a,x)=>a+x.losses,0)),
    hormones:lobes.map(l=>[l.interest.level,l.fluid.fast,l.fluid.slow])};
  return data;
}
const command=f=>[f.center,f.torque,f.up,f.nest,f.cord,f.energy];
if(job==='life'){
  reset();
  let block=[];
  const book={genome:digest(genome),world:kind,chapters:[]};
  for(let t=0;t<end;t++){
    if(t%span===0)save('state'+t,snapshot());
    const f=sample();block.push(f);
    if(sea.t%span===0){
      const on=f.births.map((v,i)=>v-f.losses[i]);
      const row={time:sea.t,on,births:f.births,losses:f.losses,energy:f.energy,meals:f.meals,
        contacts:block.filter(x=>x.touch.some(r=>r.some(Boolean))).length,hash:digest(block.map(command))};
      book.chapters.push(row);save('film'+(t+1-span),block);block=[];
      console.log(kind,sea.t,on.reduce((a,b)=>a+b),row.contacts,row.energy.toFixed(3));
    }
  }
  save('state'+end,snapshot());save('book',book);
}else if(job==='restart'){
  const t=span*7;
  restore(get('state'+t));
  const trace=Array.from({length:span},sample);
  assert.equal(digest(trace.map(command)),get('book').chapters[7].hash);
  const ref=get('state'+(t+span));
  assert.equal(digest(ref.body?snapshot():sea.save()),digest(ref));
  console.log(kind,'restart matched');
}else if(job==='forks'){
  const {investigation}=await import('../cajal/childhood.mjs');
  investigation({world,sea,reset,get,save,sample,restore,snapshot,digest,kind});
}else if(job==='arm'){
  const i=Number(process.argv[6]);
  assert(Number.isInteger(i)&&i>=0&&i<8);
  reset();
  const brain=sea.brain,base=brain.step.bind(brain);
  brain.cut.detached=true;
  brain.step=s=>{
    const cmd=base(s);
    cmd.torque.forEach((v,j)=>{if(j!==i){v.fill(0);cmd.suck[j].fill(0)}});
    return cmd;
  };
  let touches=0;
  for(let t=0;t<2*span;t++){
    sea.step();touches+=Number(sea.last.touch[i].some(Boolean));
    assert(sea.cmd.torque.every((a,j)=>j===i||a.every(v=>v===0)));
  }
  assert(!brain.lobes[0].field);
  save('solo'+i,{arm:brain.lobes[i],touches});
  console.log(kind,i,touches);
}else if(job==='join'){
  const {join}=await import('../cajal/kraken_join.mjs');
  join({world,sea,reset,get,save,sample,kind,g});
}else if(job==='matched'){
  const {nest}=await import('../docs/kraken/nest.mjs');
  reset();
  // Exact physical history is owned by Sea. These two sets of isolated
  // trees only read copies of its pre-step motor and descending inputs.
  const tests=[false,true].map(cutLocal=>({cut:{cutLocal},plasticity:g,lobes:nodes.slice(0,8).map(()=>({})),counts:[]}));
  for(let t=0;t<end;t++){
    const L=sea.brain.lobes,field=L[0].field,motors=L.map(l=>l.mantle),slow=L.map(l=>l.odor?.slow??Array(9).fill(0));
    const f=sample();
    for(const test of tests){
      const odor=L.map((l,j)=>({local:l.odor.fast.slice(1).map((v,i)=>Math.tanh(g.nest.scent*(v-.72*slow[j][i+1])))}));
      test.lobes[0].field=field;
      test.lobes.forEach((l,i)=>l.mantle=motors[i]);
      nest(test,{...sea.last,odor});
      test.counts.push(test.lobes.flatMap(l=>l.tree).filter(a=>a.bud).length);
    }
    if(t%span===span-1){
      assert.deepEqual(tests[0].lobes.map(l=>l.tree),L.map(l=>l.tree));
      assert.equal(digest(f.torque),digest(get('film'+(t+1-span)).at(-1).torque));
    }
  }
  save('matched',tests.map(x=>x.counts));
  console.log(kind,tests.map(x=>x.counts.at(-1)));
}else if(job==='paths'){
  const mode=process.argv[6];
  assert(['central','local','neither'].includes(mode));
  reset();
  Object.assign(sea.brain.cut,{cutLocal:mode!=='local',cutBulb:mode!=='central'});
  const results=[];
  for(let stage=0;stage<10;stage++){
    const block=Array.from({length:span},sample),f=block.at(-1);
    results.push({hash:digest(block.map(command)),on:f.births.map((v,i)=>v-f.losses[i]),center:f.center});
  }
  save('path-'+mode,results);
  console.log(mode,results.map(a=>a.on.reduce((s,v)=>s+v,0)));
}else if(job==='background'){
  const t=Number(process.argv[6]),start=get('state'+t);
  const output={};
  for(const mode of ['unmodified','meanOnly','contrastOnly','cutBulb','dark']){
    restore(start);
    world.dark=mode==='dark';
    sea.brain.cut[mode]=true;
    const rows=Array.from({length:200},sample);
    if(t===250&&mode==='unmodified')assert.deepEqual(rows.slice(0,span).map(command),get('film250').map(command));
    if(['contrastOnly','unmodified'].includes(mode))save(mode+t,rows);
    output[mode]=rows.map(f=>({
      radius:f.arms.reduce((r,a)=>r+Math.hypot(a[8][0]-f.center[0],a[8][1]-f.center[1])/8,0),
      mean:f.bulb.reduce((v,x)=>v+x/8,0),torque:f.torque.flat().reduce((v,x)=>v+x/64,0),
      sites:f.births.reduce((v,x,i)=>v+x-f.losses[i],0)
    }));
  }
  save('background'+t,output);
  console.log(t,Object.fromEntries(Object.entries(output).map(([m,a])=>[m,a.at(-1).radius])));
}else if(job==='replay'){
  // Portable late fork. Read but never overwrite the signed-off history.
  const folder='kraken/results/childhood-v1/';
  const state=JSON.parse(gunzipSync(readFileSync(folder+'rich-state1250.gz')));
  const expected=json(folder+'childhood.json').background['1250'];
  const mode=process.argv[6]??'contrastOnly';
  assert(Object.hasOwn(expected,mode));
  restore(state);
  sea.brain.cut[mode]=true;
  world.dark=mode==='dark';
  const rows=Array.from({length:200},sample);
  const f=rows.at(-1);
  const radius=f.arms.reduce((r,a)=>r+Math.hypot(a[8][0]-f.center[0],a[8][1]-f.center[1])/8,0);
  assert(Math.abs(radius-expected[mode].end.radius)<1e-10);
  save('replay-'+mode,rows);
  console.log(mode,radius);
}else throw Error('Unknown experiment');
sea.close();
