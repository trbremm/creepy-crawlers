/** Stateful shelf organs feeding a compiled scalar schedule. No World or Lamp in the controller. */
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {createInterface} from 'node:readline';
import {pathToFileURL} from 'node:url';
import {createStepper, prepare} from './engine.mjs';
import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
import K from '../docs/frankenbolt/listening.js';
import Tap from '../docs/bolt/tapear.js';
import weights from '../docs/bolt/tapear-weights.js';

function references() {
  const files = ['engine.mjs','robot_live.mjs','../docs/frankenbolt/parts.js',
    '../docs/frankenbolt/live.js','../docs/frankenbolt/listening.js',
    '../docs/bolt/tapear.js','../docs/bolt/tapear-weights.js'];
  return Object.fromEntries(files.map(path => [path, createHash('sha256')
    .update(readFileSync(new URL(path, import.meta.url), 'utf8').replaceAll('\r\n','\n')).digest('hex')]));
}

function grow(lessons) {
  const line = new K.Listener();
  assert.ok(lessons && !Array.isArray(lessons) && Object.keys(lessons).length, 'Missing ear lessons');
  for (const [label, rows] of Object.entries(lessons)) {
    assert.ok(label && Array.isArray(rows) && rows.every(r => Array.isArray(r) && r.length === 4));
    const shapes = K.assemble(rows);
    assert.ok(shapes.length === 1 && line.teach(label, shapes[0]), 'Unresolved lesson ' + label);
  }
  return line;
}

function detect(rows) {
  if (!rows.length) return null;
  assert.ok(rows.length >= 2 && rows.every((r,i) =>
    [r.t,r.x,r.y,r.z].every(Number.isFinite) && (!i || r.t > rows[i-1].t)), 'Invalid sensor frame');
  const {p, pulses} = Tap.listen(weights.hard, rows);
  return {p, hard:pulses.map(t => 1000*t), times:rows.map(r => 1000*r.t)};
}

function organ({part, params}) {
  switch (part) {
    case 'adaptive_clock': {
      assert.ok(['position','live','fixed'].includes(params.mode), 'Unknown clock mode');
      const brain = new Franken.Brain(params.mode);
      return ({beat}) => {
        const tick = brain.forecast();
        const surprise = brain.sense(beat);
        return {tick, surprise, cells:brain.ring.body.length, packet:brain.ring.packet(),
                edit:brain.edit, held:brain.held};
      };
    }
    case 'tap_ear': return ({rows}) => ({detection:detect(rows)});
    case 'knock_ear': {
      const ear = grow(params.lessons);
      return ({phrase, sensor}) => {
        const read = ear.hear(phrase);
        let stationary = null, recovered_ms = null;
        if (sensor) {
          const {hard, times, p} = sensor;
          const q = K.strongest(ear.probe(hard, times), p);
          if (q?.score > .2) recovered_ms = q.t;
          stationary = ear.hear(recovered_ms === null ? hard : q.ps).answer;
        }
        return {word:read.answer, peaks:read.peaks, stationary, recovered_ms};
      };
    }
    case 'word_is':
      assert.ok(typeof params.label === 'string' && params.label.length);
      return ({word}) => ({match:word === params.label});
    default: throw Error('Unknown organ ' + part);
  }
}

function instantiate(payload) {
  const organs = payload.organs.map(g => ({...g, run:organ(g)}));
  const motor = createStepper(prepare(payload.program, []));
  return frame => {
    const {x_m, beat, knocks=[], recording=[]} = frame;
    assert.ok(Number.isFinite(x_m) && typeof beat === 'boolean' &&
      Array.isArray(knocks) && Array.isArray(recording) &&
      Object.keys(frame).every(k => ['x_m','beat','knocks','recording'].includes(k)), 'Invalid observation');
    assert.ok(knocks.every((t,i) => Number.isFinite(t) && (!i || t > knocks[i-1])) &&
      (!knocks.length || knocks.at(-1)-knocks[0] <= 4200), 'Expected one ordered phrase within 4200 ms');
    const signals = new Map([['@x_m',x_m],['@beat',beat],['@knocks',knocks],['@recording',recording]]);
    const trace = Object.create(null);
    for (const {id, inputs, run} of organs) {
      const result = run(Object.fromEntries(Object.entries(inputs).map(([k,source]) =>
        [k, typeof source === 'string' ? signals.get(source) : source])));
      trace[id] = result;
      for (const [k,v] of Object.entries(result)) signals.set(id+'.'+k, v);
    }
    const [drive_mps] = motor(Object.entries(payload.bridges).map(([port,source]) =>
      [payload.program.inputs[port][0], signals.get(source)]));
    assert.ok(Number.isFinite(drive_mps), 'Invalid motor output');
    return {drive_mps, trace};
  };
}

function verify(payload) {
  assert.equal(payload.kind, 'robot_live');
  assert.deepEqual(payload.references, references(), 'Live robot reference changed, rebuild and retest');
  assert.deepEqual(payload.seed, FrankenParts.seed, 'Signed ring seed mismatch');
  assert.ok(Array.isArray(payload.cases) && payload.cases.length);
  let ticks = 0, checks = 0;
  for (const c of payload.cases) {
    assert.ok(Number.isInteger(c.ticks) && c.ticks > 0 && c.checks.some(k => k.port === 'drive_mps'));
    const frames = Array.from({length:c.ticks}, (_,i) => ({...c.default, ...c.at?.[i]}));
    for (const k of Object.keys(c.at ?? {})) assert.ok(Object.hasOwn(frames,k) && k !== 'length');
    const first = frames.map(instantiate(payload));
    assert.deepEqual(frames.map(instantiate(payload)), first, 'Reset differs');
    for (const {tick,port,equals} of c.checks) {
      assert.ok(Number.isInteger(tick) && tick >= 0 && tick < c.ticks);
      const value = port.split('.').reduce((obj,k) => obj?.[k], first[tick]);
      assert.notEqual(value, undefined, 'Unknown check port '+port);
      assert.deepEqual(value, equals, c.name+' tick '+tick+' '+port+' got '+JSON.stringify(value));
    }
    ticks += c.ticks;
    checks += c.checks.length;
  }
  return {message:'live robot | '+ticks+' ticks x 2 with reset, '+checks+' checks'};
}

export function loadLive(artifact) {
  const {payload, sha256} = artifact;
  assert.equal(artifact.format, 'drfrankenstein-volume');
  assert.equal(artifact.version, 1);
  assert.equal(createHash('sha256').update(JSON.stringify(payload)).digest('hex'), sha256);
  verify(payload);
  let step = instantiate(payload);
  const controller = frame => step(frame);
  controller.reset = () => { step = instantiate(payload); };
  return controller;
}

async function main(action) {
  const lines = createInterface({input:process.stdin, crlfDelay:Infinity});
  let payload, step;
  for await (const line of lines) {
    const row = JSON.parse(line);
    if (action === 'references') return console.log(JSON.stringify(references()));
    if (action === 'verify') return console.log(JSON.stringify(verify(row)));
    if (!payload) {
      payload = row;
      verify(payload);
      step = instantiate(payload);
    } else if (row === null) {
      step = instantiate(payload);
      console.log('{}');
    } else {
      console.log(JSON.stringify(step(row)));
    }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  main(process.argv[2]).catch(e => {
    console.log(JSON.stringify({error:e.message}));
    console.error(e.message);
    process.exitCode = 1;
  });
