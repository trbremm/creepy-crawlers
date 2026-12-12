import assert from 'node:assert/strict';
import {trial} from './axis-fixtures.mjs';
import {stones} from '../docs/bolt/recall/course.js';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
for(const seed of [11,23,47])for(const x of [.5,.44,.56]){
  const r=trial({seed,course:[[x,.49]],stones},makeAxis(records));
  const erased=trial({seed,course:[[x,.49]],stones,rememberContact:false},makeAxis(records));
  console.log(seed,x,r.targets,r.contacts,erased.targets,erased.contacts);
  assert.equal(r.targets,1);
  assert.equal(r.contacts,1);
  assert.equal(erased.targets,0);
  assert.ok(erased.contacts>1);
}
