/** Compare separate twins and independent instances of the referenced organs. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {loadLive} from '../volumes/robot_live.mjs';
import K from '../docs/frankenbolt/listening.js';
import Tap from '../docs/bolt/tapear.js';

globalThis.Knocks = K;
const load = path => loadLive(JSON.parse(readFileSync(path)));
const step = load(process.argv[2] ?? new URL('../volumes/robots/listening.compiled.json', import.meta.url));
const phrase = (name,loss=-1) => K.example(K.words[name]).filter((_,i) => i !== loss);
function original() {
  const world = new Franken.World('position'), line = world.growEar();
  // Teach incrementally as the original page does, with no access to the genome.
  for (const word in K.words) {
    const rows = [];
    for (const lost of [0,4,1,2]) {
      rows.push(phrase(word,lost));
      const shapes = K.assemble(rows);
      if (shapes.length === 1 && !line.branches.has(word)) line.teach(word, shapes[0]);
    }
  }
  return world;
}
const sample = (x_m,beat,knocks=[]) => ({x_m,beat,knocks});
const ref = original();
for (const word in K.words) for (let loss=-1; loss<5; loss++) {
  const knocks = phrase(word,loss);
  const {word:answer,peaks} = step(sample(1,false,knocks)).trace.ear;
  assert.equal(answer,word);
  assert.deepEqual({answer,peaks},ref.hearWord(knocks));
}

function trial(offset, parked, period=12) {
  step.reset();
  const world = original(), twin = FrankenParts.createTwin({start:[.32,.825]});
  const events = new Map([[39,phrase('stop',4)], [46,[0,210,630,1450]],
                          [50,phrase('again')], [57,phrase('here',3)]]);
  const rows = [];
  for (let t=0;t<240;t++) {
    // All histories get identical flashes from tick 24 onward.
    const end = 24+5*period;
    const beat = t<24 ? t>=offset && (t-offset)%8===0 : t<end ? (t-24)%period===0 : (t-end)%8===0;
    const knocks = (parked && events.get(t)) || [];
    const answer = knocks.length ? world.hearWord(knocks).answer : null;
    const r = world.tick(beat);
    const {drive_mps:v,trace:{pulse:p,ear}} = step(sample(twin.observe().position[0],beat,knocks));
    assert.equal(ear.word,answer);
    if (t===46) assert.equal(answer,null);
    assert.deepEqual([p.tick,p.surprise,p.packet,p.edit,p.cells,p.held],
                     [r.pred,r.surprise,r.packet,r.edit,r.n,r.hold]);
    assert.equal(v,r.drive || 0);
    if (p.edit) {
      assert.equal(p.edit.before.id,p.packet.id);
      assert.equal(p.edit.before.v,p.packet.v);
    }
    const cmd = {speed:Math.abs(v),heading:v<0?Math.PI:0};
    for (let j=0;j<40;j++) twin.step(cmd);
    const obs = twin.observe();
    assert.deepEqual([obs.position[0],obs.velocity[0]],[r.x,r.velocity]);
    rows.push({t,p,v});
  }
  return rows;
}

for (const [offset,period] of [[0,12],[1,12],[2,12],[0,16]]) {
  const a = trial(offset,false,period), b = trial(offset,true,period);
  assert.deepEqual(a.map(r=>r.p),b.map(r=>r.p));
  assert.ok(b.slice(39,57).every(r=>!r.v));
  assert.ok(a.slice(39,57).some(r=>r.v));
  const pushes = rows => rows.slice(57).filter(r=>r.v).slice(0,3).map(r=>r.t);
  assert.deepEqual(pushes(a),pushes(b));
  const edits = b.filter(r=>r.p.edit).map(({t,p})=>[t,p.cells,p.packet.id,p.packet.v]);
  if (period===12) {
    const packet = b[49].p.packet;
    assert.deepEqual([packet.id,packet.v], [['B',1],['A',1],['B',-1]][offset]);
    assert.equal(packet.phase,1);
    assert.deepEqual(pushes(b),[60,72,84]);
  } else assert.ok(edits.some(([,n])=>n===8));
  console.log(JSON.stringify({offset,period,edits,resumed:pushes(b)}));
}

// Stationary weak-knock fixture from the original ear. No command enters the latch.
for (const gain of [1,0]) {
  step.reset();
  const seed=14629107, rng=Tap.rng(seed+998000), full=K.example(K.words.again,50,rng);
  const start=rng.uniform(1.13,1.34);
  const rec=Tap.record('phrase',.25,seed,null,full.map(t=>start+t/1000),[1,gain,1,0,1]);
  const {trace,drive_mps} = step({x_m:1,beat:true,recording:rec.rows});
  assert.equal(trace.ear.stationary,gain ? 'again' : null);
  assert.equal(trace.ear.word,null);
  assert.equal(drive_mps,.72);
  console.log({gain,stationary:trace.ear.stationary,recovered_ms:trace.ear.recovered_ms});
}
