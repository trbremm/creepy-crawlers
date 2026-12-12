import {Startle} from '../docs/bolt/recall/startle.js';
import habit from '../docs/habit/ring.js';
import engine from '../docs/habit/engine.js';
import router from './terrain-router.mjs';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {trial} from './axis-fixtures.mjs';
import {stones,start} from '../docs/bolt/recall/course.js';
import {Terrain} from '../docs/bolt/recall/terrain.js';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
const require=createRequire(import.meta.url);
const brain=require('../docs/memory/engine.js');
const parts=require('../docs/memory/parts.json');
const {PlaceRegister}=require('../docs/bolt/place-memory.js');
const create=()=>{
  const terrain=new Terrain(brain,parts,PlaceRegister,router);
  terrain.pilotMemory=new Startle(engine,habit);
  return terrain;
};
const axis=makeAxis(records);
const run=(terrain,x,seed)=>trial({terrain,selfMemory:terrain.pilotMemory,seed,stones,course:[[x,.49]]},axis);
for(const seed of [11,23,47])for(const x of [.43,.50,.57]){
  const memory=create(), first=run(memory,.5,seed);
  assert.equal(first.contacts,1);
  assert.equal(first.targets,1);
  for(const cells of memory.levels)assert.equal([...cells.values()].filter(c=>c.signal>.3).length,1);
  const place=[...memory.levels[0].values()].find(c=>c.signal>.3);
  for(const level of memory.levels.slice(1))for(const cell of level.values()){
    assert.equal(cell.bit,undefined);
    cell.preview=0;
  }
  memory.lastWarning=null;
  assert.ok(memory.recall(start,[x,.49]));
  const saved=place.bit;
  place.bit=null;
  assert.equal(memory.recall(start,[x,.49]),null);
  place.bit=saved;
  for(const mode of ['quiet-up','quiet-down']){
    const copy=create();
    run(copy,.5,seed);
    copy.mode=mode;
    const cut=run(copy,x,seed+100);
    assert.ok(!cut.predicted && cut.contacts===1 && cut.targets===1);
    assert.equal(copy.reads,0);
  }
  const next=run(memory,x,seed+100), erased=run(create(),x,seed+100);
  assert.equal(memory.reads,4);
  assert.ok(next.predicted && next.contacts===0 && next.targets===1);
  assert.ok(!erased.predicted && erased.contacts===1 && erased.targets===1);
  console.log(seed,x,first.contacts,next.predicted,next.contacts,next.targets,erased.contacts);
}

// Both lines cross the same warned region. Only the first passes near
// the remembered cell. An empty child must not become a second stone.
const map=create();
map.write([.51,.85],true);
map.travel([.71,.85]);
assert.ok(map.recall(start,[.5,.49]));
assert.equal(map.recall([.72,1.18],[.72,.49]),null);
assert.equal(map.familiarity([.71,.85]),1);
assert.equal(map.familiarity([.65,.85]),.25);
assert.equal(map.familiarity([.59,.85]),1/16);
assert.equal(map.familiarity([1.5,.85]),0);
// Shift the stone, retaining only the contact port. No layout is supplied to Terrain.
for(const [center,goal] of [[[.77,1.18],[1.14,1.18]],[[.30,1.18],[.08,1.18]],[[.50,.70],[.50,.32]]]){
  const memory=create();
  const visit=seed=>trial({terrain:memory,selfMemory:memory.pilotMemory,seed,stones:[center],course:[goal]},axis);
  const a=visit(61), b=visit(91);
  assert.ok(a.contacts===1 && a.targets===1 && b.predicted && b.contacts===0 && b.targets===1);
  console.log(center,a.contacts,a.targets,b.predicted,b.contacts,b.targets);
}

// Two occupied patches in one region, plus the same address in a
// different row. Retrieval cannot borrow a ring from a neighbouring bank.
const shared=create();
for(const point of [[.51,.76],[.71,.96],[.51,1.26]])shared.write(point,true);
assert.deepEqual(shared.levels.map(cells=>[...cells.values()].filter(c=>c.signal>.3).length),[3,3,2]);
assert.deepEqual(shared.recall([.51,.60],[.51,1.48]),[.53125,.78125]);
assert.deepEqual(shared.recall([.51,1.48],[.51,.60]),[.53125,1.28125]);
assert.equal(create().recall(start,[.5,.49]),null);
for(const active of [[],[0],[35,36]]){
  const rival=new Terrain(brain,parts,PlaceRegister,{blank:()=>({active}),advance:()=>{}});
  rival.write([.51,.85],true);
  assert.equal(rival.lastWarning,undefined);
  assert.ok(rival.banks.flat().every(cell=>cell===null));
}
// Same explored cells and same queries for every history. Vary only the
// warning. A coarse address is insufficient if it merges different answers.
const points=Array.from({length:16},(_,i)=>[.5+(i%4+.5)/16,.75+((i>>2)+.5)/16]);
const paths=[];
for(let i=0;i<8;i++){
  const d=(i+.5)/16;
  paths.push([[.5+d,.4],[.5+d,1.35]],[[.25,.75+d],[1,.75+d]]);
}
const histories=[null,...points].map(point=>{
  const memory=create();
  points.forEach(p=>memory.travel(p));
  if(point)memory.write(point,true);
  const codes=memory.levels.map(cells=>[...cells.values()].map(c=>Number(c.signal>.3)).join(''));
  const answers=paths.map(([from,to])=>Number(Boolean(memory.recall(from,to)))).join('');
  return {codes,answers};
});
const states=histories[0].codes.map((_,level)=>new Set(histories.map(h=>h.codes[level])).size);
const distinctions=new Set(histories.map(h=>h.answers)).size;
console.log({states,distinctions});
assert.deepEqual(states,[17,5,2]);
assert.equal(distinctions,17);
// Natural triggers, with no intervention labels or injected impulses.
for(const seed of [11,23,47])for(const brush of [true,false]){
  const memory=create(), labels=new Set();
  const r=trial({seed,terrain:memory,selfMemory:memory.pilotMemory,course:brush?[[.5,.4]]:[[.85,.54]],
    stones:brush?[[.60,.85]]:[],observe(p){
      if(p.midroll.count)labels.add(p.midroll.label);
    }},axis);
  assert.equal(r.targets,1);
  assert.equal(r.contacts,Number(brush));
  assert.equal(r.retries,0);
  assert.equal(memory.lastWarning,undefined);
  assert.ok(memory.pilotMemory.last.strength>0);
  assert.ok(labels.has(brush?'Counter-turn':'Regain grip'));
}
