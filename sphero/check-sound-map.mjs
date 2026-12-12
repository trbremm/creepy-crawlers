import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {Terrain} from '../docs/bolt/recall/terrain.js';
import {SoundMap,ListeningTrip,infer} from '../docs/bolt/recall/sound-map.js';
import {stones,start} from '../docs/bolt/recall/course.js';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
import router from './terrain-router.mjs';
import {trial} from './axis-fixtures.mjs';
const require=createRequire(import.meta.url);
const brain=require('../docs/memory/engine.js');
const parts=require('../docs/memory/parts.json');
const {PlaceRegister}=require('../docs/bolt/place-memory.js');
const ear=require('../docs/bolt/thumper.js');
const axis=makeAxis(records);
function create(){
  return new SoundMap(new Terrain(brain,parts,PlaceRegister,router),PlaceRegister);
}
function visit(map,source,seed,options={}){
  const listening=new ListeningTrip(map,ear,start);
  const vibration=ear.wave(source,'flat',options);
  if(!options.untuned)listening.tune(vibration);
  let body;
  const r=trial({terrain:map.terrain,seed,stones,course:listening.course,observe(p,t){
    if(!t){p.listening=listening;p.vibration=vibration;body=p.ball;}
  }},axis);
  const miss=Math.hypot(source[0]-body.pos[0],source[1]-body.pos[1]);
  return {recalled:listening.recalled,fit:listening.fit?.goal,targets:r.targets,miss:+miss.toFixed(3),
    time:+r.seconds.toFixed(2),drive:+r.drive.toFixed(2),contacts:r.contacts};
}
const cases=[];
const development=process.argv.includes('--development');
const positions=development?[[.35,.52],[1.29,.74],[1.04,.36]]:[[.53,.46],[1.23,.66],[1.08,.33]];
const options={offset:development?0:.05};
for(const p of positions)for(const seed of (development?[71,93,127]:[17,47,103])){
  const m=create(), c=create();
  const first=visit(m,p,seed,options);
  assert.deepEqual(visit(c,p,seed,options),first);
  assert(m.display().every(cell=>cell.bands.every(Number.isFinite)));
  const count=m.display().length;
  assert.equal(m.recall().length,count);
  for(const mode of ['quiet-up','quiet-down']){
    m.terrain.mode=mode;
    assert.equal(m.recall().length,0);
    assert.equal(new ListeningTrip(m,ear,start).recalled,false);
  }
  m.terrain.mode='both';
  const regionCount=c.terrain.levels[2].size;
  c.clear();
  assert.equal(c.display().length,0);
  assert.equal(c.terrain.levels[2].size,regionCount);
  const warm=visit(m,p,seed,options), erased=visit(c,p,seed,options);
  assert.equal(erased.recalled,false);
  console.log(JSON.stringify({p,seed,count,first,warm,erased}));
  cases.push({first,warm,erased});
}
const median=xs=>xs.sort((a,b)=>a-b)[4];
for(const arm of ['first','warm','erased']){
  const rows=cases.map(c=>c[arm]);
  console.log(arm,{near:rows.filter(r=>r.fit&&r.miss<=.15).length,
    recalled:rows.filter(r=>r.recalled).length,seconds:median(rows.map(r=>r.time)),
    joules:median(rows.map(r=>r.drive)),contacts:rows.reduce((n,r)=>n+r.contacts,0)});
}
if(!development){
  assert(cases.every(c=>c.warm.recalled&&c.warm.fit&&c.warm.miss<=.15));
  for(const key of ['time','drive'])
    assert(median(cases.map(c=>c.warm[key]))<median(cases.map(c=>c.erased[key])));
}
for(const options of [{delay:false},{offset:.05,untuned:true},{offset:.05}]){
  const r=visit(create(),[1.29,.74],71,options);
  console.log('control',options,r);
  if(options.delay===false||options.untuned)assert.equal(r.fit,undefined);
  else assert(r.fit&&r.miss<=.15);
}
assert.equal(infer(Array.from({length:10},(_,i)=>({pos:[start[0]+i*.05,start[1]],cycles:i*.1})),start,.4),null);
