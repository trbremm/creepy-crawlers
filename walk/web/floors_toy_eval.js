// node walk/web/floors_toy_eval.js ARM W0 NW SECS > out.json : the critters toy's arena on its island with the grown floors (ARM = floors) or
// without them (ARM = flat: the floors are not grown, as before 2026-12-09). Library bug (watched) + the other arena bugs, spider on.
// Per world: food eaten by all arena bugs, per bug: stair/bridge/ramp crossings, drifts down, floors visited, share of ticks off the island.
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'docs', 'critters', 'index.html'), 'utf8'), tail = "requestAnimationFrame(tick);\n}";
if (!html.includes(tail)) throw new Error('page tail not found'); const hooked = path.join(__dirname, '..', '..', 'docs', 'critters', 'eval_hook_' + process.pid + '.html');
fs.writeFileSync(hooked, html.replace(tail, "requestAnimationFrame(tick);\nwindow.__T = code => eval(code);\n}"));
const [arm = 'floors', w0 = 1, nw = 4, secs = 120, eff = '1', ecost = ''] = process.argv.slice(2);   // eff: the effort layer on (1) or off (0) (log 2026-12-09 effort)
(async () => {
  const br = await chromium.launch(), pg = await br.newPage();
  await pg.addInitScript(() => { let s = 1; window.__seed = x => { s = x >>> 0; }; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; });
  pg.on('pageerror', e => process.stderr.write('pageerror ' + e.message + '\n'));
  await pg.goto('file://' + hooked); await pg.waitForTimeout(500);
  const res = await pg.evaluate(([arm, w0, nw, secs, eff, ecost]) => window.__T(`(() => { const arm = ${JSON.stringify(arm)}, w0 = ${w0}, nw = ${nw}, secs = ${secs}; const out = []; if (typeof effortOn !== 'undefined') effortOn = ${eff === '1'}; if (${ecost !== ''} && typeof EFF !== 'undefined') EFF.cost = ${ecost === '' ? 0 : ecost};
    for (let w = w0; w < w0 + nw; w++) {
      setType('libbug'); window.__seed(1000 + w * 7919); newWorld(); ctl = libBrain(libbugSel, env.ns); ctxSave(WA);
      if (arm === 'flat') { FLW = FLO = FLD = null; for (let i = 0; i < moths.length; i++) if (moths[i].fl) moths[i] = mothAt(spot(6)); for (const B of AG) { const e = B.c && B.c.env; if (e && offBase(e.vf)) { e.vf.reg = 0; e.vf.z = 0; e.pos = spot(5, 25); } } ctxLoad(WA); }
      const T = Math.round(secs / 0.02), off = new Map(); let t = 0;
      for (; t < T; t++) { arenaStep(); steps++; for (const B of AG) if (B.c && B.c.env && offBase(B.c.env.vf)) off.set(B, (off.get(B) || 0) + 1); }
      const bugs = AG.filter(B => B.c && B.c.env).map(B => { const v = B.c.env.vf || { st: { links: 0, falls: 0, visits: {} } }; return { effD: B.c.env.eff && B.c.env.eff.n ? B.c.env.eff.Dsum / B.c.env.eff.n : 1, eaten: B === WA ? eaten : B.c.eaten, links: v.st.links, falls: v.st.falls, floors: 1 + Object.keys(v.st.visits).filter(k => +k !== 0).length, off: (off.get(B) || 0) / T, dead: B.dead ? B.dead.cause : null }; });
      out.push({ world: w, floors: FLO ? FLO.regs.length - 1 : 0, mothsOnFloors: moths.filter(m => m.fl).length, moths: moths.length, bugs, eatenAll: bugs.reduce((a, b) => a + b.eaten, 0), deaths: Object.assign({}, deaths) });
    }
    return out; })()`), [arm, +w0, +nw, +secs, eff, ecost]);
  console.log(JSON.stringify({ arm, effort: eff === '1', w0: +w0, nw: +nw, secs: +secs, worlds: res }));
  await br.close(); fs.unlinkSync(hooked);
})();
