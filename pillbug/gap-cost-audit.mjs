import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';

// Instrument the original observer, leaving the body and the BOLT controls intact.
const probe = new URL('./gap-probe.mjs', import.meta.url);
const destination = process.argv[2];
assert.ok(destination, "Pass a fresh .jsonl output path");
writeFileSync(destination, "", {flag:"wx"});
const rows = [];
const paths = [];
let cost = 'flat', run, index, previous, tick;
const sample = s => ({t:s.time, xy:s.position.slice(), energy:s.energy, contacts:s.stoneContacts});
globalThis.gapAudit = {
  start(ratio, fixture, seed, avoid, mirror, state) {
    index = rows.length;
    if (cost === 'motor') index -= paths.length;
    else paths.push([]);
    tick = 0;
    previous = sample(state);
    run = {ratio, fixture, seed, avoid, mirror, cost, firstMoveDifference:null, failure:null};
    if (cost === 'motor') {
      const base = rows[index];
      for (const key of ['ratio','fixture','seed','avoid','mirror']) assert.equal(run[key],base[key]);
    }
    rows.push(run);
  },
  step(state) {
    tick++;
    const now = sample(state);
    if (cost === 'flat') paths[index].push(now);
    else {
      const base = paths[index][tick-1];
      if (!run.firstMoveDifference && (!base || now.xy.some((x,i)=>x!==base.xy[i])))
        run.firstMoveDifference = tick;
    }
    run.ticks = tick;
  },
  fail(error,state,stone,medial) {
    if (error.code !== 'ERR_ASSERTION' || error.message !== 'body must not overlap a stone') throw error;
    if (!run.failure) run.failure = {tick,previous,at:sample(state),stone,medial,
      penetration:stone.radius+0.036-medial,
      flat:paths[index][tick-1]??null};
  },
  end(state) {previous = sample(state);}
};
registerHooks({load(url,ctx,next) {
  const result = next(url,ctx);
  if (url.split('?')[0] !== probe.href) return result;
  let source = Buffer.from(result.source).toString().replace(/\r\n/g,"\n");
  function patch(needle, replacement) {
    assert.equal(source.split(needle).length,2,needle);
    source = source.replace(needle,replacement);
  }
  patch('seed, avoid, clockAngle:', 'seed, avoid, rollCost:"'+cost+'", clockAngle:');
  patch('let enteredWithBias = null;', 'let enteredWithBias = null; gapAudit.start(world.aperture/(2*.036), GAP_TRIALS[seed-1], seed, avoid, mirror, state);');
  patch('scorer.update(state);','scorer.update(state); gapAudit.step(state);');
  const check = "assert.ok(medial + 1e-8 >= stone.radius + 0.036, 'body must not overlap a stone');";
  patch(check,'try { '+check+' } catch(e) { gapAudit.fail(e,state,stone,medial); }');
  patch('    }\n  }\n  return { ...scorer.result(), arrived:', '    }\n    gapAudit.end(state);\n  }\n  return { ...scorer.result(), arrived:');
  patch('console.log(JSON.stringify({ cases, hillside }, null, 2));','');
  return {...result,source};
}});
for (cost of ['flat','motor']) {
  try {
    await import(probe.href+'?'+cost);
  } finally {
    writeFileSync(destination,rows.map(r=>JSON.stringify(r)).join('\n')+'\n');
    console.log(cost, rows.length, rows.filter(r=>r.cost===cost&&r.failure).length);
  }
}
assert.equal(rows.length,108);
