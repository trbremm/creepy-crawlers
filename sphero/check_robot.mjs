/** Compare a compiled robot to the original fixed Frankenbolt in separate twins. */
import assert from 'node:assert/strict';
import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
import {loadRobot} from '../volumes/robot.mjs';

const file = process.argv[2];
assert.throws(() => loadRobot(file, 'bolt_direct'), /mismatch/);
const step = loadRobot(file, 'frankenbolt');
assert.throws(() => step({position:[1]}, 0), /observation/);
assert.throws(() => step({position:[NaN], park:false}, 0), /observation/);
const custom = process.argv.slice(3).map(Number);
assert.ok(custom.every(t => Number.isInteger(t) && t >= 0 && t < 400), 'park ticks must be 0..399');
for (const parked of [[], custom.length ? custom : [8, 24, 80]]) {
  const ref = new Franken.World('fixed'), lamp = new Franken.Lamp();
  const twin = FrankenParts.createTwin({start:[.32,.825]});
  const pushes = [];
  for (let t = 0; t < 400; t++) {
    ref.parked = parked.includes(t);
    const expected = ref.tick(lamp.sample(t));
    const cmd = step({...twin.observe(), park:ref.parked}, t);
    const drive = cmd.heading ? -cmd.speed : cmd.speed;
    assert.equal(drive, expected.drive || 0, 'drive at ' + t);
    if (drive) pushes.push([t, drive]);
    for (let j = 0; j < 40; j++) twin.step(cmd);
    const obs = twin.observe();
    assert.equal(obs.position[0], expected.x, 'position at ' + t);
    assert.equal(obs.velocity[0], expected.velocity, 'velocity at ' + t);
  }
  const turns = pushes.filter(([,v], i) => i && pushes[i-1][1] !== v);
  console.log(JSON.stringify({parked, matched:400, pushes:pushes.length, turns}));
  if (!custom.length) assert.ok(turns.length >= 2);
  step.reset();
}
