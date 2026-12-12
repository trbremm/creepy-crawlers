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
const create=()=>new Terrain(brain,parts,PlaceRegister,router);
const axis=makeAxis(records);
const run=(terrain,x,seed)=>trial({terrain,seed,stones,course:[[x,.49]]},axis);
for(const seed of [11,23,47])for(const x of [.43,.50,.57]){
  const memory=create(), first=run(memory,.5,seed);
  assert.equal(first.contacts,1);
  assert.equal(first.targets,1);
  for(const cells of memory.levels)assert.equal([...cells.values()].filter(c=>c.signal>.3).length,1);
  const parent=[...memory.levels[1].values()].find(c=>c.signal>.3);
  const saved=parent.bit;
  parent.bit=null;
  assert.equal(memory.recall(start,[x,.49]),null);
  parent.bit=saved;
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
  const visit=seed=>trial({terrain:memory,seed,stones:[center],course:[goal]},axis);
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
