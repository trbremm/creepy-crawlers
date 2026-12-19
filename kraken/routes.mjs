import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_routes.cjs';
import {Sea,angles} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const folder=process.argv[2],job=process.argv[3],id=Number(process.argv[4]??0);
const genome=json(folder+'/genome.json');
const tuned=['beat','stress','wider'].includes(job);
const {nodes,plasticity}=mendel.read(tuned?{...genome,orders:[1,2],version:3}:['school','film','late','fresh','valve','show','majority','lastBlock','jitter'].includes(job)?{...genome,version:2}:genome);
assert.throws(()=>mendel.read({...genome,answer:1}));
if(job==='show'){
  const config=json('docs/kraken/routes.json');
  assert.deepEqual(plasticity.routes,config.routes);
  assert.deepEqual(config.weights,json('kraken/results/rhythm-v1/live0.json').weights);
}
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);
const learned=json('kraken/results/rhythm-v1/live'+id+'.json').weights;
sea.drive='arms';
function reset(bank,cut={}){
  sea.foodCount=0;
  sea.reset();
  for(let i=0;i<8;i++)sea.place(i,[20+i,20]);
  sea.mj.mj_forward(sea.m,sea.d);
  Object.assign(sea.brain.cut,{readOnly:true},cut);
  sea.brain.lobes.flatMap(l=>l.rhythm).forEach((c,j)=>c.weights=learned[j].slice());
  if(bank)sea.brain.lobes.forEach((l,i)=>l.channel.weights=bank[i].slice());
}
function offer(i,sign,angle=1.285,r=1.34){
  const [x,z]=sea.center,a=sea.d.qpos[2]+sign*angle;
  sea.place(i,[x+r*Math.cos(a),z+r*Math.sin(a)]);
}
function bank(){return sea.brain.lobes.map(l=>l.channel.weights.slice());}
const gaps=[6,11,13,18],labels=[1,-1,-1,1];
function train(world,cut={}){
  let w;
  for(const [k,gap] of gaps.entries()){
    reset(w,cut);
    const s=sea.sense();
    for(let t=0;t<=gap;t++)sea.brain.step({...s,pulse:Number(t===0||t===gap)});
    sea.foodCount=1;
    offer(0,world*labels[k]);
    sea.mj.mj_forward(sea.m,sea.d);
    sea.brain.step(sea.sense());
    w=bank();
  }
  return w;
}
function trial(w,gap,options={}){
  const {cut={},angle=1.285,r=1.34,lag=1,film=false}=options;
  if(options.school){
    sea.restore(options.school);
    Object.assign(sea.brain.cut,cut);
  }else reset(w,{lock:true,...cut});
  const sense=sea.sense.bind(sea);
  let pulse=0;
  sea.sense=()=>({...sense(),pulse});
  if(options.pair)sea.sense=()=>({...sense(),pair:sea.t===options.school.t?options.pair:undefined});
  const frames=[];
  let before;
  let first=0,at=-1,flow,held=0,streak=[0,0];
  const onset=gap+lag;
  for(let t=0;t<onset+(options.window??80);t++){
    pulse=Number(options.onsets?options.onsets.includes(t):t===0||t===gap);
    if(t===onset){
      if(options.audit)before=[...sea.d.qpos,...sea.d.qvel];
      sea.foodCount=2;
      for(let j=0;;j++){
        assert(j<=60);
        offer(0,-1,angle,r+.02*j);offer(1,1,angle,r+.02*j);
        sea.mj.mj_forward(sea.m,sea.d);
        if(!options.clearance)break;
        let touching=false;
        for(let h=0;h<sea.d.ncon;h++){
          const c=sea.d.contact.get(h);
          if([...c.geom].some(v=>v===65||v===66))touching=true;
          c.delete?.();
        }
        if(!touching)break;
      }
    }
    sea.step();
    if(options.observe)options.observe(sea,t-onset);
    if(t===onset)flow=sea.brain.lobes.map(l=>l.channel.flow);
    const hits=[false,false];
    for(let n=0;n<sea.d.ncon;n++){
      const c=sea.d.contact.get(n);
      for(const j of c.geom)if(j===65||j===66)hits[j-65]=true;
      c.delete?.();
    }
    if(t<onset||!options.school&&t===onset)assert.ok(!hits.some(Boolean));
    if(hits.some(Boolean)&&at<0){
      at=t-onset;
      first=Number(hits[1])-Number(hits[0]);
    }
    streak=streak.map((v,k)=>hits[k]?v+1:0);
    if(first)held=Math.max(held,streak[(first+1)/2]);
    if(film)frames.push({center:sea.center,arms:sea.arms,angle:sea.d.qpos[2],food:sea.food,
      flow:sea.brain.lobes.map(l=>l.channel.flow),hits,pulse});
    if(!film&&at>=0&&t>=onset+at+24)break;
  }
  delete sea.sense;
  return {first:at===0?0:first,at,held,flow,before,...(film?{frames}:{})};
}
if(job==='pilot'||job==='joint'||job==='linear'){
  const cut={[job]:true};
  const rows=[];
  for(const world of [1,-1]){
    const w=train(world,cut);
    for(const [k,gap] of gaps.entries()){
      const r=trial(w,gap,{cut});
      rows.push({world,gap,target:world*labels[k],...r});
      console.log(gap,world*labels[k],r.first,r.at,r.held,r.flow.map(x=>+x.toFixed(2)).join(' '));
    }
  }
  writeFileSync(folder+'/'+job+'.json',JSON.stringify(rows,null,2)+'\n');
}
if(job==='panel'){
  const rows=[];
  const sides=[1,-1].map(world=>train(world,{joint:true}));
  // A reversal swaps only the stored contacts. A blind read sees zero new conductance bias.
  const tests=[
    ['both',{}],['drop5',{drop:0}],['drop7',{drop:1}],
    ['reverse5',{reverse:0}],['reverse7',{reverse:1}],
    ['zero',{zero:true}],['swap',{swap:true}]];
  for(const [name,change] of tests){
    for(const [k,g] of gaps.entries()){
      const gap=g+35;
      for(const [index,world] of [1,-1].entries()){
        const w=change.zero?sides[0].map(l=>l.map(()=>0)):sides[change.swap?1-index:index];
        const [angle,r]=[[1.25,1.39],[1.30,1.36],[1.27,1.44]][id];
        const record=trial(w,gap,{cut:{joint:true,...change},angle,r,lag:4});
        rows.push({name,world,target:world*labels[k],gap,angle,r,...record});
      }
    }
    const a=rows.filter(v=>v.name===name);
    console.log(id,name,a.filter(v=>v.first===v.target).length,a.filter(v=>!v.first).length);
  }
  writeFileSync(folder+'/panel'+id+'.json',JSON.stringify({sides,rows})+'\n');
}
if(job==='stack'||job==='movie'){
  const rows=[];
  const sides=[1,-1].map(world=>train(world,{joint:true}));
  // Matched pairs have the same last gap, sum of gaps and number of events.
  const patterns=[[6,18,6],[11,13,6],[6,18,11],[11,13,11],
    [13,11,13],[18,6,13],[13,11,18],[18,6,18]];
  for(const name of job==='movie'?['shunt']:['all','shunt','recent']){
    for(const pattern of patterns){
      const onsets=[0];
      for(const dt of pattern)onsets.push(onsets.at(-1)+dt);
      const vote=Math.sign(pattern.reduce((v,dt)=>v+labels[gaps.indexOf(dt)],0));
      for(const [index,world] of [1,-1].entries()){
        const record=trial(sides[index],onsets.at(-1),{onsets,
          cut:{joint:true,shunt:name!=='all',recent:name==='recent'},lag:4,film:job==='movie'});
        rows.push({name,world,target:world*vote,pattern,...record});
      }
    }
    const a=rows.filter(v=>v.name===name);
    console.log(id,name,a.filter(v=>v.first===v.target).length,a.filter(v=>!v.first).length);
  }
  writeFileSync(folder+'/'+job+id+'.json',JSON.stringify(rows)+'\n');
}
function school(world,gapsForSchool=gaps,lessons=[gapsForSchool]){
  reset(null);
  sea.brain.cut.readOnly=false;
  if(plasticity.routes.retention)sea.brain.cut.immature=true;
  const sense=sea.sense.bind(sea);
  let pulse=0;
  sea.sense=()=>({...sense(),pulse});
  const order=[[0,1,2,3],[2,0,3,1],[3,2,1,0]][id];
  for(const lesson of lessons)for(const k of order){
    for(let t=0;t<=lesson[k]+3;t++){
      pulse=Number(t===0||t===lesson[k]);
      sea.step();
    }
    sea.foodCount=1;
    offer(0,world*labels[k],1.285,2.1);
    sea.mj.mj_forward(sea.m,sea.d);
    pulse=0;
    sea.step();
    assert.equal(sea.d.ncon,0);
    sea.place(0,[20,20]);
    sea.foodCount=0;
    sea.mj.mj_forward(sea.m,sea.d);
    for(let t=0;t<6;t++)sea.step();
  }
  delete sea.sense;
  return sea.save();
}
if(job==='school'||job==='film'||job==='late'){
  const rows=[];
  const patterns=[[6,18,6],[11,13,6],[6,18,11],[11,13,11],
    [13,11,13],[18,6,13],[13,11,18],[18,6,18]];
  for(const world of [1,-1]){
    const born=school(world);
    const cases=job==='film'?patterns.slice(0,2):patterns;
    for(const pattern of cases){
      const onsets=[0];
      for(const dt of pattern)onsets.push(onsets.at(-1)+dt);
      const vote=Math.sign(pattern.reduce((v,dt)=>v+labels[gaps.indexOf(dt)],0));
      const record=trial(null,onsets.at(-1),{onsets,school:born,lag:4,...(job==='school'?{}:{angle:1.14,r:1.53}),film:job==='film'});
      rows.push({pattern,world,target:vote*world,...record});
    }
    if(job==='school'){
      const repeat=trial(null,30,{onsets:[0,6,24,30],school:JSON.parse(JSON.stringify(born)),lag:4});
      const {first,at,held,flow}=rows.at(-8);
      assert.deepEqual(repeat,{first,at,held,flow});
    }
  }
  console.log(job,id,rows.filter(r=>r.target===r.first).length,rows.filter(r=>r.held>=25).length);
  writeFileSync(folder+'/'+job+id+'.json',JSON.stringify(rows)+'\n');
}
if(job==='clock'){
  const rows=[],sides=[1,-1].map(world=>train(world,{joint:true}));
  // Insert a relay on every edge of both rings, holding the projection orders.
  for(const [name,periods,factor] of [['slower',[10,14],1],['retimed',[10,14],2]]){
    sea.plasticity=mendel.read({...genome,periods}).plasticity;
    for(const [k,g] of gaps.entries())for(const [i,world] of [1,-1].entries()){
      const gap=g*factor;
      const r=trial(sides[i],gap,{cut:{joint:true},lag:4});
      rows.push({name,world,target:labels[k]*world,gap,...r});
    }
    const a=rows.filter(v=>v.name===name);
    console.log(id,name,a.filter(r=>r.first===r.target).length,a.filter(r=>r.at<1).length);
  }
  writeFileSync(folder+'/clock'+id+'.json',JSON.stringify(rows)+'\n');
}
if(job==='fresh'||job==='valve'||job==='show'){
  const rows=[];
  const [angle,r]=[[1.115,1.51],[1.16,1.49],[1.13,1.56]][id];
  for(const world of [1,-1]){
    const born=school(world);
    for(const tail of job==='show'?[11]:gaps){
      const suffix=tail===6||tail===18?[11,13,tail]:[6,18,tail];
      const pair=[];
      for(const start of [[6,18],[11,13]]){
        const pattern=start.concat(suffix),onsets=[0];
        for(const dt of pattern)onsets.push(onsets.at(-1)+dt);
        const vote=Math.sign(pattern.reduce((v,dt)=>v+labels[gaps.indexOf(dt)],0));
        const rec=trial(null,onsets.at(-1),{onsets,school:born,lag:4,angle,r,film:job==='show',
          audit:true,cut:{reverseValve:job==='valve'}});
        rows.push({pattern,angle,r,world,target:vote*world,...rec});
        pair.push(rec);
      }
      assert.deepEqual(pair[0].before,pair[1].before);
    }
  }
  console.log(job,id,rows.filter(r=>r.target===r.first).length,rows.filter(r=>r.held>=25).length);
  writeFileSync(folder+'/'+job+id+'.json',JSON.stringify(rows)+'\n');
}
if(job==='majority'||job==='lastBlock'){
  const rows=[];
  for(const world of [1,-1]){
    const born=school(world);
    const group=[];
    for(let bits=0;bits<8;bits++){
      const blocks=[0,1,2].map(j=>(bits>>j)&1);
      const pattern=blocks.flatMap(b=>b?[6,18]:[11,13]);
      const onsets=[0];
      for(const dt of pattern)onsets.push(onsets.at(-1)+dt);
      const vote=Math.sign(blocks.reduce((sum,b)=>sum+2*b-1,0));
      const record=trial(null,72,{onsets,school:born,lag:4,angle:1.14,r:1.53,
        audit:true,cut:{recent:job==='lastBlock'}});
      group.push(record.before);
      rows.push({pattern,world,bits,target:vote*world,...record});
    }
    for(const state of group)assert.deepEqual(state,group[0]);
  }
  console.log(job,id,rows.map(r=>r.first===r.target?'+':r.at===0?'x':'-').join(''));
  writeFileSync(folder+'/'+job+id+'.json',JSON.stringify(rows)+'\n');
}
if(job==='jitter'||tuned){
  const rows=[];
  for(const world of [1,-1]){
    const born=school(world);
    for(const delta of job==='wider'?[-2,2]:job==='beat'?[0]:[-1,1])for(let bits=0;bits<8;bits++){
      const blocks=[0,1,2].map(j=>(bits>>j)&1);
      const pattern=blocks.flatMap(b=>b?[6,18]:[11,13]);
      const onsets=[0];
      for(const dt of pattern)onsets.push(onsets.at(-1)+dt);
      // Move only the middle pulse of block id. All other events stay fixed.
      onsets[1+2*id]+=delta;
      const vote=Math.sign(blocks.reduce((sum,b)=>sum+2*b-1,0));
      const record=trial(null,72,{onsets,school:born,lag:4,angle:1.14,r:1.53});
      rows.push({onsets,world,bits,delta,target:vote*world,...record});
    }
  }
  console.log(job,id,rows.filter(r=>r.target===r.first).length);
  writeFileSync(folder+'/'+job+id+'.json',JSON.stringify(rows)+'\n');
}
if(job==='transfer'||job==='transferFilm'){
  const {transfer}=await import('./spectrum.mjs');
  transfer({id,school,trial,folder,film:job==='transferFilm'});
}
if(job==='spectrum'){
  const {run}=await import('./spectrum.mjs');
  run({id,school,trial,folder,sea});
}
if(job==='autopsy'){
  const {inspect}=await import('../cajal/spectrum.mjs');
  inspect({id,school,trial,folder,sea});
}
if(['tide','pulseSurvey','phaseTest','tideFilm'].includes(job)){
  const {run}=await import('./retention.mjs');
  run({id,school,sea,trial,folder,job,offer});
}
if(['reverse','dose','fuel'].includes(job)){
  const {run}=await import('./reversal.mjs');
  run({id,school,sea,trial,folder,offer,job});
}
if(['mouth','feed','filmFeed','lean','longFeed'].includes(job)){
  const {run}=await import('./forage.mjs');
  run({id,school,sea,folder,offer,job});
}
if(job==='billReplay'){
  const {replay}=await import('../cajal/bill_replay.mjs');
  replay({id,school,sea,folder});
}
if(['omission','silentLong','missingGrip','ghost'].includes(job)){
  const {run}=await import('../cajal/omission.mjs');
  run({id,school,sea,folder,job});
}
if(job==='waveWindows'||job==='waveBalance'){
  const {run}=await import('../cajal/grove_windows.mjs');
  run({id,sea,folder,trial,balance:job==='waveBalance'});
}
if(['surfaceSchool','surfaceWake','surfaceMatch'].includes(job)){
  const {run}=await import('../cajal/grove_wake.mjs');
  run({sea,folder,job,id});
}
if(job==='surfBody'){
  const {run}=await import('../cajal/grove_surf_body.mjs');
  run({id,sea,folder,trial});
}
if(job==='skinRestart'){
  sea.restore(JSON.parse(readFileSync(0,'utf8')));
  Object.assign(sea.brain.cut,{lock:true,blindGrove:true});
  const commands=[],tip=[];
  for(let i=0;i<10;i++){
    sea.step();
    commands.push([...sea.d.ctrl]);
    tip.push(sea.last.touch[1][7]);
  }
  console.log(JSON.stringify({commands,tip}));
}
if(job==='skin'){
  const {run}=await import('../cajal/grove_skin.mjs');
  run({id,sea,folder,trial,genome});
}
if(['waveMechanics','waveAngles','waveClock','waveBit'].includes(job)){
  const {run}=await import('../cajal/grove_mechanics.mjs');
  run({id,sea,folder,trial,fresh:job!=='waveMechanics',clock:job==='waveClock'||job==='waveBit',bit:job==='waveBit'});
}
if(job==='waveMotor'){
  const {run}=await import('../cajal/grove_motor.mjs');
  run({id,sea,folder,trial});
}
if(job==='waveContact'){
  const {run}=await import('../cajal/grove_contact.mjs');
  run({id,sea,folder,trial});
}
if(job==='waveGain'){
  const {run}=await import('../cajal/grove_gain.mjs');
  run({id,sea,folder,trial});
}
if(job==='wave'||job==='waveFilm'){
  const {run}=await import('../cajal/grove_wave_swim.mjs');
  run({id,sea,folder,trial,film:job==='waveFilm'});
}
if(job==='grove'){
  const {run}=await import('../cajal/grove_swim.mjs');
  run({id,sea,folder,trial});
}
if(job==='pressure'||job==='pressureFilm'){
  const {run}=await import('../cajal/pressure.mjs');
  run({id,sea,folder,job});
}
if(job==='abandon'){
  const {run}=await import('../cajal/abandon.mjs');
  run({id,school,sea,folder});
}
sea.close();
assert.equal(attempts,0);
