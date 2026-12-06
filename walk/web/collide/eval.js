// Headless check for critter collisions (2026-12-06). Usage: node collide/eval.js <page.html> <seed> <seconds> [out.json]
// Builds the page like build.py, seeds Math.random, runs the arena without drawing, and measures every 5 steps:
//  clip  = bug-steps where some body circle behind the head is more than 0.15 m inside a stone, post, log or the shore
//  over  = bug pairs whose bodies overlap by more than 0.15 m
// plus the arena's own life numbers (food, mate visits, deaths, births).
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const [,, pagePath, seedS = '1', secS = '120', outPath] = process.argv;
const dir = path.dirname(path.resolve(__filename)) + '/..';
let p = fs.readFileSync(pagePath, 'utf8');
p = p.replace('/*SIM*/', fs.readFileSync(dir + '/sim.js', 'utf8')).replace('/*RULES*/', fs.readFileSync(dir + '/rules.js', 'utf8')).replace('/*LEARN*/', fs.readFileSync(dir + '/learner.js', 'utf8'));
if (p.includes('/*TAPE*/')) { const w = JSON.parse(fs.readFileSync(dir + '/tape_lobe.json')).W; p = p.replace('/*TAPE*/', fs.readFileSync(dir + '/tape.js', 'utf8') + '\nTAPE.load(' + JSON.stringify(w) + ');\n'); }
if (p.includes('/*RHY*/')) { const w = JSON.parse(fs.readFileSync(dir + '/rhythm_lobe.json')).W; p = p.replace('/*RHY*/', fs.readFileSync(dir + '/rhythm.js', 'utf8') + '\nRHY.load(' + JSON.stringify(w) + ');\n'); }
{ const k = p.lastIndexOf('}\n\n</script>'); p = p.slice(0, k) + 'window.__ev = s => eval(s);\n' + p.slice(k); }   // a door into the page's block scope, for this test only
const tmp = `/tmp/collide_${process.pid}.html`; fs.writeFileSync(tmp, p);
(async () => {
  const br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 900, height: 700 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(s => { let a = s >>> 0; Math.random = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; window.requestAnimationFrame = () => 0; }, +seedS * 7919 + 13);   // no animation loop: the test steps the arena itself, so runs repeat exactly
  await pg.goto('file://' + tmp); await pg.waitForTimeout(500);
  const res = await pg.evaluate(([N, F, NB, BT, TH]) => window.__ev(`(() => { const N = ${N}, FEEL = ${F};
    paused = true;
    const circ = e => {            // body circles in world coordinates, head excluded (index 0 is the head)
      const out = [];
      if (e.segs) { const [c, psi] = e.shape(e.q); e.segs.forEach((g, k) => { const r = g.W / 2, m = Math.max(1, Math.round(g.L / (1.4 * r))); for (let j = 0; j < m; j++) { const f = m === 1 ? 0 : (0.5 - (j + 0.5) / m) * g.L; out.push([...e.world([c[k][0] + f * Math.cos(psi[k]), c[k][1] + f * Math.sin(psi[k])]), r, k]); } }); }
      else if (e.world && e.shape && e.b) e.world().forEach((q, k) => out.push([q[0], q[1], 0.25, k]));
      else out.push([e.pos[0], e.pos[1], 0.4, 0]);
      return out; };
    if (typeof feelOthers !== 'undefined') feelOthers = FEEL; if (${NB}) bodiesApart = () => {}; if (typeof bumpTurn !== 'undefined') bumpTurn = ${BT}; if (typeof thinObst !== 'undefined') thinObst = ${TH}; const seen = new Map(), lastP = new Map(), kd = {}, stuckW = new Map(); let stuck = 0, stuckN = 0;
    let clip = 0, clipD = 0, over = 0, over2 = 0, samples = 0, bugSteps = 0;
    const t0 = performance.now();
    for (let i = 0; i < N; i++) {
      arenaStep(); steps++;
      if (i % 5) continue; samples++;
      for (const B of AG) if (B.c) seen.set(B, [B.c.eaten || 0, B.c.mates || 0, B.t]);
      for (const B of AG) { if (B.dead || B.under || !B.c) { lastP.delete(B); continue; } const p = B.c.env.pos, q = lastP.get(B); if (q) { const k = kd[B.t] || (kd[B.t] = [0, 0]); k[0] += Math.hypot(p[0] - q[0], p[1] - q[1]); k[1] += 0.1; } lastP.set(B, p.slice());
        if (i % 250 === 0) { const w = stuckW.get(B); if (w) { stuckN++; if (Math.hypot(p[0] - w[0], p[1] - w[1]) < 1) stuck++; } stuckW.set(B, p.slice()); } }
      const L = AG.filter(B => !B.dead && !B.under), C = L.map(B => circ(B.c.env));
      for (let a = 0; a < L.length; a++) { bugSteps++; let worst = 0;
        for (const s of C[a]) if (s[3] > 0) for (const o of nearStones([s[0], s[1]], 2)) { const d = o[2] + s[2] - Math.hypot(o[0] - s[0], o[1] - s[1]); if (d > worst) worst = d; }
        if (worst > 0.15) { clip++; clipD += worst; }
        for (let b = a + 1; b < L.length; b++) { let w = 0; for (const s of C[a]) for (const t of C[b]) { const d = s[2] + t[2] - Math.hypot(s[0] - t[0], s[1] - t[1]); if (d > w) w = d; } if (w > 0.15) over++; if (w > 0.5) over2++; } }
    }
    const ms = performance.now() - t0;
    let eat = 0, mt = 0; for (const B of AG) if (B.c) seen.set(B, [B.c.eaten || 0, B.c.mates || 0, B.t]); const ek = {}; for (const [, v] of seen) { eat += v[0]; mt += v[1]; ek[v[2]] = (ek[v[2]] || 0) + v[0]; }
    return { steps: N, ms: Math.round(ms), msPerStep: +(ms / N).toFixed(3), bugSteps, clipFrac: +(clip / bugSteps).toFixed(4), clipMeanDepth: clip ? +(clipD / clip).toFixed(3) : 0, overlapPairsPerSample: +(over / samples).toFixed(3), deepOverlapPairsPerSample: +(over2 / samples).toFixed(3), aliveSecByKind: Object.fromEntries(Object.entries(kd).map(([k, v]) => [k, Math.round(v[1])])), speedByKind: Object.fromEntries(Object.entries(kd).map(([k, v]) => [k, +(v[0] / v[1]).toFixed(3)])), stuckFrac: +(stuck / Math.max(1, stuckN)).toFixed(4), eaten: eat, eatenByKind: ek, mateVisits: mt, bugsSeen: seen.size, deaths: Object.assign({}, deaths), births: typeof births !== 'undefined' ? births : null, alive: AG.filter(B => !B.dead).length };
  })()`), [Math.round(+secS / 0.02), process.env.FEEL === '0' ? 'false' : 'true', process.env.NOBUG === '1' ? 'true' : 'false', +(process.env.BT ?? 1), process.env.THIN === '1' ? 'true' : 'false']);
  res.seed = +seedS; res.feel = process.env.FEEL !== '0'; res.noBugPush = process.env.NOBUG === '1'; res.bumpTurn = +(process.env.BT ?? 1); res.thinObst = process.env.THIN === '1'; res.errors = errs.slice(0, 5); res.page = pagePath;
  console.log(JSON.stringify(res));
  if (outPath) fs.writeFileSync(outPath, JSON.stringify(res, null, 1));
  await br.close(); fs.unlinkSync(tmp);
})();
