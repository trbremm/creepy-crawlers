// Stock-toy fixture capture adapted from 0105355b:fly/compiled_flight_probe.mjs.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync} from 'node:fs';

const docs = new URL('../../docs/fly/', import.meta.url);
const read = name => readFileSync(new URL(name, docs), 'utf8');
const assets = {};
for (const name of ['fly_parts', 'fly_norm', 'fly_calib', 'fly_field']) {
  new Function('window', read(name + '.js'))(assets);
}
const html = read('index.html');
const start = html.indexOf('<script>', html.indexOf('src="fly_field.js"')) + '<script>'.length;
const end = html.indexOf('// ---------------------------------------------------------------- drawing', start);
assert(end > start);
const toy = new Function('window', read('adder.js') + html.slice(start, end) + `
  return {
    dt: DT, step: tick, names: NAMES,
    begin(world, frames) {
      rngS = world;
      for (let i = 0; i < 3; i++) rnd();
      opt.seed = '1';
      reset();
      brain.A = brain.A.map((adder, i) => ({
        step(a, b) {
          if (i === 0) frames.push([]);
          const out = adder.step(a, b);
          frames.at(-1).push({a: a.slice(), b: b.slice(), out: out.slice()});
          return out;
        },
      }));
    },
  };
`)(assets);

// Full input digests from seed 1 in 0105355b:volumes/results/fly_cut_emitted_20261212.json.
const worlds = [
  [751, '076a8881814aa064a3baa7ee31e3e53cafaa0c23de3e03b8eeaf1910b1700c94'],
  [787, '2802ec757dbd0e167baf5962db04a45bafd0ee4879ac3eb7248bea7b153e51f4'],
];
const timeline = [];
const checks = [];
for (const [world, expectedDigest] of worlds) {
  const frames = [];
  toy.begin(world, frames);
  for (let i = 0; i < Math.round(20 / toy.dt); i++) toy.step();
  assert.equal(frames.length, 20000);
  const digest = createHash('sha256')
    .update(JSON.stringify(frames.map(frame => frame.map(({a, b}) => [a, b])))).digest('hex');
  assert.equal(digest, expectedDigest, `world ${world} input trace`);
  for (const [index, frame] of frames.slice(0, 12).entries()) {
    const [[eye, flow], [, tilt], [, halt], [height, vz], [heading, yawRate]] = frame.map(({a, b}) => [a, b]);
    const tick = timeline.length;
    timeline.push({reset: index === 0 && tick > 0, inputs: {eye, flow, tilt, halt, height, vz, heading, yawRate}});
    for (const [portIndex, port] of toy.names.entries()) {
      checks.push({tick, port, equals: frame[portIndex].out});
    }
  }
}

const output = process.argv[2];
assert(output, 'Usage: node volumes/bench/capture_fly_artifact.mjs <new-fixture.json>');
// Keep a row or assertion per line so committed changes can be reviewed.
const list = rows => rows.map(row => '    ' + JSON.stringify(row)).join(',\n');
writeFileSync(output, `{\n  "name": "fly_worlds_751_787",\n  "timeline": [\n${list(timeline)}\n  ],\n  "checks": [\n${list(checks)}\n  ]\n}\n`, {flag: 'wx'});
