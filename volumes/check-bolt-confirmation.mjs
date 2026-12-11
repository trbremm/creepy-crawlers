/** Exact bounded-confirmation socket. Run the independent boundary trace on all backends. */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { prepare, run, verify } from './engine.mjs';

const literal = value => ({ value });
const node = (op, ...inputs) => ({ op, inputs });
const previous = (from, initial) => ({ from, initial, delay: 1 });
const zero = literal(0), one = literal(1);
const inputs = { now: 'scalar', sample: 'scalar', present: 'flag', agrees: 'flag', reset: 'flag' };
const nodes = {};
// Integer clocks. Convert the signed threshold {-1,0,1} into a positive-only predicate.
function positive(name, value) {
  nodes[name + '_sign'] = node('threshold', value, one, one);
  nodes[name + '_shift'] = node('add', name + '_sign.out', one);
  nodes[name + '_high'] = node('threshold', name + '_shift.out', literal(2), one);
  nodes[name] = node('nonzero', name + '_high.out');
  return name + '.out';
}

nodes.negative_sample = node('half', '@sample');
nodes.age = node('add', '@now', 'negative_sample.out');
nodes.negative_age = node('half', 'age.out');
const future = positive('future', 'negative_age.out');
nodes.remaining = node('add', literal(4), 'negative_age.out');
const timely = positive('timely', 'remaining.out');
nodes.negative_last = node('half', previous('last.out', -1));
nodes.advance = node('add', '@sample', 'negative_last.out');
const newer = positive('newer', 'advance.out');
nodes.new_value = node('select', newer, one, zero);
nodes.before_deadline = node('select', timely, 'new_value.out', zero);
nodes.delivered = node('select', '@present', 'before_deadline.out', zero);
nodes.allowed = node('select', future, zero, 'delivered.out');
nodes.accept = node('nonzero', 'allowed.out');
nodes.next_last = node('select', 'accept.out', '@sample', previous('last.out', -1));
nodes.last = node('select', '@reset', '@now', 'next_last.out');
nodes.decay = node('add', previous('ttl.out', 0), literal(-1));
nodes.decaying = node('select', positive('has_time', 'decay.out'), 'decay.out', zero);
nodes.observed = node('select', '@agrees', 'remaining.out', zero);
nodes.updated = node('select', 'accept.out', 'observed.out', 'decaying.out');
nodes.ttl = node('select', '@reset', zero, 'updated.out');
nodes.valid = node('nonzero', 'ttl.out');

// Each row specifies acquisition tick (null means no packet), agreement, reset,
// and expected TTL measured from acquisition. No reference output is generated.
const rows = [
  [null,false,false,0], [1,true,false,4], [1,true,false,3], [3,false,false,0],
  [2,true,false,0], [4,true,false,3], [null,false,false,2], [4,true,false,1],
  [4,true,false,0], [3,true,false,0], [10,true,false,4], [11,true,true,0],
  [11,true,false,0], [14,true,false,0], [14,true,false,4], [null,false,false,3],
  [null,false,false,2], [null,false,false,1], [null,false,false,0], [15,true,false,0],
  [19,true,false,3],
];
const timeline = Object.fromEntries(Object.entries(inputs).map(([name,type]) =>
  [name, { default: type === 'flag' ? false : 0, at: {} }]));
const checks = [];
for (const [tick, [sample, agrees, reset, ttl]] of rows.entries()) {
  const values = { now: tick, sample: sample ?? 0, present: sample !== null, agrees, reset };
  for (const [name,value] of Object.entries(values)) timeline[name].at[tick] = value;
  checks.push({tick, port: 'ttl', equals: ttl}, {tick, port: 'valid', equals: ttl > 0});
}
const descriptor = { version: 1, entry: 'reference', modules: { reference: { inputs, nodes,
  outputs: { ttl: {type:'scalar',source:'ttl.out'}, valid: {type:'flag',source:'valid.out'} } } },
  cases: [{name:'freshness',ticks:rows.length,inputs:timeline,checks}] };

const work = mkdtempSync(join(tmpdir(), 'bolt-confirmation-'));
try {
  const source = join(work, 'reference.json');
  writeFileSync(source, JSON.stringify(descriptor));
  let baseline;
  for (const prune of [false, true]) {
    const output = join(work, prune + '.json'), emitted = join(work, prune + '.mjs');
    execFileSync('python', [fileURLToPath(new URL('./engine.py', import.meta.url)), source,
      '--out', output, '--emit-js', emitted, ...(prune ? ['--prune-dead'] : [])], { stdio: 'inherit' });
    const data = JSON.parse(readFileSync(output));
    verify(data);
    const trial = data.runs[0];
    const prepared = prepare(trial.program, trial.timeline);
    const interpreted = run(prepared);
    const { runners } = await import(pathToFileURL(emitted));
    assert.deepEqual(runners[0](prepared.timeline), interpreted);
    if (prune) assert.deepEqual(interpreted, baseline);
    baseline = interpreted;
  }
  console.log(rows.length + ' boundary ticks matched exact Python, interpreted and emitted JS, full and pruned.');
} finally {
  rmSync(work, { recursive: true, force: true });
}
