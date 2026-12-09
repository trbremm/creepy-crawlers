// node walk/web/mem_toy_eval.js ARM W0 NW SECS [SPIDER] > out.json : the place memory test (a copy of danger_toy_eval.js): the library bug of the critters toy (docs/critters/index.html; it loads ../style/pyro.js)
// in NW fresh island worlds (seeds W0..W0+NW-1, the same worlds for every arm), SECS simulated seconds each, the whole arena running as in the
// toy (other bugs, spider, pits). ARM = off | map (the page's Memory buttons; eyes ring+danger d1). Per world: food eaten by the watched library bug,
// ticks its head was in contact with water (inside a pond's radius + 0.3 m, or within 0.3 m of the shore), ticks near water (danger points
// within 4 m), how it died (if it did) and when. The run stops at the bug's death.
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
// the page keeps its state in a block, so a copy of it gets a hook that evaluates code inside that block (out/eval_hook.html)
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'docs', 'critters', 'index.html'), 'utf8'), tail = "requestAnimationFrame(tick);\n}";
if (!html.includes(tail)) throw new Error('page tail not found'); const hooked = path.join(__dirname, '..', '..', 'docs', 'critters', 'eval_hook_' + process.pid + '.html');
fs.writeFileSync(hooked, html.replace(tail, "requestAnimationFrame(tick);\nwindow.__T = code => eval(code);\n}"));
const [arm = 'map', w0 = 1, nw = 4, secs = 90, spider = 1, sparse = 0] = process.argv.slice(2);   // sparse 1: no food patch kept round the bug (VPATCH 0): only the island's own moths and berries   // spider 0: no chasing spider (cleaner food and pit numbers)
(async () => {
  const br = await chromium.launch(), pg = await br.newPage();
  await pg.addInitScript(() => { let s = 1; window.__seed = x => { s = x >>> 0; }; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; window.requestAnimationFrame = () => 0; });
  pg.on('pageerror', e => process.stderr.write('pageerror ' + e.message + '\n'));
  await pg.goto('file://' + hooked);
  const res = await pg.evaluate(([arm, w0, nw, secs, spider, sparse]) => window.__T(`(() => { const arm = ${JSON.stringify(arm)}, w0 = ${w0}, nw = ${nw}, secs = ${secs}, spider = ${spider}; VPATCH = ${sparse} > 0 ? 0 : 10;
    const out = [];
    for (let w = w0; w < w0 + nw; w++) {
      setType('libbug'); libbugEyes = 'd1'; libbugMem = arm !== 'off'; memMoth = arm !== 'berry'; MEM_G = arm === 'dim' ? 0.3 : 0.6; window.__seed(1000 + w * 7919); newWorld(); ctl = libBrain(libbugSel, env.ns); ctxSave(WA); if (!spider) pred = null;   // same world for every arm
      const A0 = WA; let wet = 0, inPit = 0, near = 0, T = Math.round(secs / 0.02), t = 0;
      for (; t < T && WA === A0 && !A0.dead; t++) { arenaStep(); steps++; if (WA !== A0 || A0.dead) break;
        if (!env.lead) { out.push({ world: w, err: "no lead", curType, t, cur }); break; } const h = env.lead(ctl.reverse)[0];
        if (!onLand(h, 0.8) || placed.some(s => s[6] === 'pond' && Math.hypot(s[0] - h[0], s[1] - h[1]) < s[2] + 0.8)) wet++; if (pits.some(P => Math.hypot(P[0] - h[0], P[1] - h[1]) < P[2])) inPit++;
        if (dangerPts(h).length) near++; }
      out.push({ world: w, eaten: A0.c && WA !== A0 ? A0.c.eaten : eaten, wet, inPit, near, ticks: t, died: A0.dead ? A0.dead.cause : null, cells: ctl && ctl.mem ? ctl.mem.cells.size : 0, writes: ctl && ctl.mem ? ctl.mem.writes : 0, pits: pits.length, ponds: placed.filter(s => s[6] === 'pond').length });
    }
    return out; })()`), [arm, +w0, +nw, +secs, +spider, +sparse]);
  console.log(JSON.stringify({ arm, w0: +w0, nw: +nw, secs: +secs, spider: +spider, sparse: +sparse, worlds: res }));
  await br.close(); fs.unlinkSync(hooked);
})();
