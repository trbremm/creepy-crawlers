import assert from 'node:assert/strict';
import {trial} from './axis-fixtures.mjs';
import {stones} from '../docs/bolt/recall/course.js';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
const axis=makeAxis(records);
for(const seed of [11,23,47]){
  for(const x of [.5,.44,.56]){
    const f={seed,course:[[x,.49]],stones};
    const r=trial(f,axis);
    const quiet=trial({...f,reflex:false},axis);
    const alone=trial({...f,rememberContact:false},axis);
    console.log(seed,x,r.targets,r.retries,quiet.targets,quiet.stalledTicks,alone.targets);
    assert.ok(r.targets===1 && r.contacts===1 && r.retries===1);
    assert.ok(r.maxStep<.01 && r.stalledTicks<quiet.stalledTicks);
    assert.ok(alone.targets===1 && alone.retries===1);
    assert.equal(quiet.retries,0);
    // Off-centre contacts can slide free unaided.
    assert.equal(quiet.targets,Number(x!==.5));
  }
  for(const second of [[.75,.85],[.75,.95],[.71,.95]]){
    const fixture={seed,course:[[.5,.49]],stones:[stones[0],second]};
    const r=trial(fixture,axis);
    const alone=trial({...fixture,rememberContact:false},axis);
    console.log(seed,second,r.targets,r.retries,r.maxStep,alone.targets);
    assert.ok(r.targets===1 && r.retries>=2 && r.maxStep<.01);
  }
}
