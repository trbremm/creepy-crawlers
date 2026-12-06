// Before/after pictures for the collision change. Usage:
//   node collide/shots.js find <page.html> <seed> <seconds>               -> list the first clip and overlap events (step, bug id, kind, depth)
//   node collide/shots.js shot <page.html> <seed> <step> <bugId> <out.png> [zoom]  -> run to <step>, centre on bug <bugId>, save the canvas
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const [,, mode, pagePath, seedS, a3, a4, a5, a6] = process.argv;
const dir = path.dirname(path.resolve(__filename)) + '/..';
let p = fs.readFileSync(pagePath, 'utf8');
p = p.replace('/*SIM*/', fs.readFileSync(dir + '/sim.js', 'utf8')).replace('/*RULES*/', fs.readFileSync(dir + '/rules.js', 'utf8')).replace('/*LEARN*/', fs.readFileSync(dir + '/learner.js', 'utf8'));
if (p.includes('/*TAPE*/')) { const w = JSON.parse(fs.readFileSync(dir + '/tape_lobe.json')).W; p = p.replace('/*TAPE*/', fs.readFileSync(dir + '/tape.js', 'utf8') + '\nTAPE.load(' + JSON.stringify(w) + ');\n'); }
if (p.includes('/*RHY*/')) { const w = JSON.parse(fs.readFileSync(dir + '/rhythm_lobe.json')).W; p = p.replace('/*RHY*/', fs.readFileSync(dir + '/rhythm.js', 'utf8') + '\nRHY.load(' + JSON.stringify(w) + ');\n'); }
{ const k = p.lastIndexOf('}\n\n</script>'); p = p.slice(0, k) + 'window.__ev = s => eval(s);\n' + p.slice(k); }
const tmp = `/tmp/shots_${process.pid}.html`; fs.writeFileSync(tmp, p);
const CIRC = `const circ = e => { const out = [];
  if (e.segs) { const [c, psi] = e.shape(e.q); e.segs.forEach((g, k) => { const r = g.W / 2, m = Math.max(1, Math.round(g.L / (1.4 * r))); for (let j = 0; j < m; j++) { const f = m === 1 ? 0 : (0.5 - (j + 0.5) / m) * g.L; out.push([...e.world([c[k][0] + f * Math.cos(psi[k]), c[k][1] + f * Math.sin(psi[k])]), r, k]); } }); }
  else out.push([e.pos[0], e.pos[1], 0.4, 0]); return out; };`;
(async () => {
  const br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 760, height: 900 }, deviceScaleFactor: 2 });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.addInitScript(s => { let a = s >>> 0; Math.random = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; window.requestAnimationFrame = () => 0; }, +seedS * 7919 + 13);   // no animation loop: the test steps the arena itself, so runs repeat exactly
  await pg.goto('file://' + tmp); await pg.waitForTimeout(500);
  if (mode === 'find') {
    const N = Math.round(+a3 / 0.02), out = await pg.evaluate(code => window.__ev(code), `(() => { ${CIRC} paused = true; const ev = [];
      for (let i = 0; i < ${N}; i++) { arenaStep(); steps++; if (i % 5) continue;
        const L = AG.filter(B => !B.dead && !B.under), C = L.map(B => circ(B.c.env));
        for (let a = 0; a < L.length; a++) { let w = 0; for (const s of C[a]) if (s[3] > 0) for (const o of nearStones([s[0], s[1]], 2)) w = Math.max(w, o[2] + s[2] - Math.hypot(o[0] - s[0], o[1] - s[1]));
          if (w > 0.4) ev.push(['clip', steps, L[a].id, L[a].t, +w.toFixed(2)]);
          for (let b = a + 1; b < L.length; b++) { let v = 0; for (const s of C[a]) for (const t of C[b]) v = Math.max(v, s[2] + t[2] - Math.hypot(s[0] - t[0], s[1] - t[1])); if (v > 0.4) ev.push(['over', steps, L[a].id + '/' + L[b].id, L[a].t + '/' + L[b].t, +v.toFixed(2)]); } }
        if (ev.length > 400) break; }
      return ev; })()`);
    for (const e of out) console.log(e.join(' '));
  } else {
    const [T, id, outP, zoom, on] = [+a3, +a4, a5, +(a6 || 1.6), +(process.env.ON || 0)];
    await pg.evaluate(code => window.__ev(code), `(() => { paused = true; const sw = v => { if (typeof collideOn !== 'undefined') { collideOn = v; feelOthers = v; } }; sw(false); while (steps < ${T}) { if (steps === ${on}) sw(true); arenaStep(); steps++; }
      const B = AG.find(B => B.id === ${id}); follow = false; const e = B.c.env, m = e.shape ? e.world(e.shape(e.q)[0][e.P >> 1]) : e.pos; cam = [m[0], m[1]]; setZoom(${zoom}); return AG.map(B => B.id + ':' + B.c.env.pos.map(v => v.toFixed(6)).join(',')).join(' '); })()`).then(r => console.log(r));
    await pg.evaluate(() => window.__ev('for (let k = 0; k < 3; k++) tick0(performance.now() + k * 16)')); await pg.waitForTimeout(100);
    await (await pg.$('#tank')).screenshot({ path: outP });
    console.log('saved', outP, errs);
  }
  await br.close(); fs.unlinkSync(tmp);
})();
