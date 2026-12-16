/* Live forager host. Start with python -S -m volumes.organ_swap. */
'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {worlds} = require('./genome_foragers.cjs');
const {live} = require('./genome_buds.cjs');
const {makeChooser, motor, digest} = require('./genome_hunger.cjs');
const frozen = require('./results/genome_hunger.json');
assert.equal(frozen.digest, digest);
const chooser = frozen.lines.find(l => l.seed === 47).best.g;
const [seed, pairs, offset] = process.argv.slice(2).map(Number);
const buffer = Buffer.alloc(256);

function step(request) {
  // Exactly one request is outstanding. The next sensation depends on this reply.
  fs.writeSync(1, JSON.stringify(request)+'\n');
  let text = '';
  while (!text.endsWith('\n')) {
    const n = fs.readSync(0, buffer, 0, buffer.length, null);
    if (!n) throw Error('Organ disconnected');
    text += buffer.toString('utf8', 0, n);
  }
  return JSON.parse(text);
}

function episode(w, hungry, side, mode) {
  const trace=[], decisions=[], pulses=[];
  let onset=null, boundary=null;
  const trial={start:0, onset:Infinity, chooser:makeChooser(chooser, hungry, 'live', decisions)};
  if (mode !== 'stock') {
    trial.organ = launch => {
      const tick=pulses.length;
      if (launch) onset=tick;
      if (mode!=='stay' && boundary===null &&
          (onset===null ? tick===39 : tick===onset+offset)) boundary=tick;
      const action=tick===boundary ? mode : 'stay';
      const reply=step({tick, side, action, launch});
      assert.equal(reply.side, boundary!==null && tick>=boundary ? 1-side : side);
      assert.equal(typeof reply.pulse, 'boolean');
      pulses.push(Number(reply.pulse));
      return reply.pulse;
    };
  }
  live(motor, w, 'live', null, trace, 26, null, trial);
  if (mode==='stock') {
    onset=Number.isFinite(trial.onset) ? trial.onset : null;
    for (let t=0;t<40;t++) pulses.push(Number(onset!==null && t>=onset && t<onset+4));
  } else {
    assert.equal(trial.onset, Infinity);
    assert.equal(pulses.length, 40);
  }
  return {trace, decisions, pulses, onset, end:trial.end};
}

function difference(a,b,read) {
  const at=a.trace.findIndex((frame,t)=>read(frame)!==read(b.trace[t]));
  return at===-1 ? null : at;
}

module.exports={step};
if (require.main===module) {
const summary={seed,pairs,offset,worlds:2*pairs,active:0,silentHungry:0,silentFed:0,late:0,
  transfers:0,connected:0,changedTurn:0,changedPosition:0,changedScent:0,
  mealsLost:0,mealsGained:0,stockHits:0,coldHits:0};
const rows=[];
let example=null;
for (const [world,w] of worlds(seed,pairs,true).entries()) {
  for (const hungry of [true,false]) {
    const stock=episode(w,hungry,0,'stock');
    const onset=stock.onset;
    const swap=onset===null ? 39 : onset+offset;
    const active=onset!==null && swap<40;
    if (active) summary.active++;
    else if (onset===null) summary[hungry?'silentHungry':'silentFed']++;
    else summary.late++;
    let cold,moved;
    for (const side of [0,1]) {
      assert.deepEqual(episode(w,hungry,side,'stay'),stock);
      moved=episode(w,hungry,side,'transfer');
      assert.deepEqual(moved,stock);
      if (swap<40) summary.transfers++;
      const control=episode(w,hungry,side,'cold');
      if (cold) assert.deepEqual(control,cold);
      cold=control;
    }
    if (!active) {
      assert.deepEqual(cold,stock);
      continue;
    }
    assert.deepEqual(cold.decisions,stock.decisions);
    assert.deepEqual(cold.trace.slice(0,swap+1),stock.trace.slice(0,swap+1));
    assert.deepEqual(cold.pulses.slice(0,swap),stock.pulses.slice(0,swap));
    assert.equal(stock.pulses[swap],1);
    assert(cold.pulses.slice(swap).every(v=>v===0));
    const root=stock.trace[swap].cells.find(c=>c.id===0);
    const connected=!!root?.inputs.length;
    const turn=difference(stock,cold,f=>f.turn);
    const position=difference(stock,cold,f=>JSON.stringify([f.x,f.y]));
    const mismatch=stock.trace.findIndex((f,t)=>f.cells.some(c=>{
      const peer=cold.trace[t].cells.find(other=>other.id===c.id);
      return peer && peer.scent!==c.scent;
    }));
    const scent=mismatch<0 ? null : mismatch;
    const signal=difference(stock,cold,f=>JSON.stringify(f.cells.map(c=>[c.id,c.signal])));
    summary.connected+=Number(connected);
    summary.changedTurn+=Number(turn!==null);
    summary.changedPosition+=Number(position!==null);
    summary.changedScent+=Number(scent!==null);
    const hit=stock.end.food>0, other=cold.end.food>0;
    summary.stockHits+=Number(hit);
    summary.coldHits+=Number(other);
    summary.mealsLost+=Number(hit && !other);
    summary.mealsGained+=Number(!hit && other);
    const row={world,hungry,onset,swap,connected,signal,turn,position,scent,hit,other};
    rows.push(row);
    if (position!==null && scent!==null && (!example || (!example.lost && hit && !other))) {
      const trace=stock.trace.map((a,t)=>{
        const b=cold.trace[t];
        return [t,stock.pulses[t],cold.pulses[t],a.turn,b.turn,
          a.cells[0]?.scent??0,b.cells[0]?.scent??0,a.food,b.food];
      });
      example={...row,lost:hit&&!other,trace,transfer:moved,resetTarget:cold};
    }
  }
}
console.log(JSON.stringify({result:{summary,rows,example}}));
}
