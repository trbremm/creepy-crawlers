// node walk/web/ref_toy_eval.js BUILD BUG W0 NW SECS [SPIDER] [TWIST] > out.json : the critters toy's library bug, current or reference build
// (docs/critters/index.html, its Build buttons: BUILD = before | now | ref | refnd (ref with the danger join as the old page adder)), in NW fresh island worlds (seeds W0..W0+NW-1, the same worlds for every
// build), SECS simulated seconds each, the whole arena running as in the toy (other bugs, spider, pits), default eyes (eye ring + danger eye),
// bending on. Per world: food eaten by the watched library bug, ticks in water and in pits, how it died and when, and its head every 50 ticks
// (so two builds can be compared tick for tick). TWIST = cur | ref | none overrides only the twist join (ref = compiled board) for parity checks.
// The run stops at the bug's death. Pattern of danger_toy_eval.js (thread "Retrofit the critters bug as reference", 2026-12-12).
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const html = fs.readFileSync(path.join(__dirname, '..', '..', 'docs', 'critters', 'index.html'), 'utf8'), tail = "requestAnimationFrame(tick);\n}";
if (!html.includes(tail)) throw new Error('page tail not found'); const hooked = path.join(__dirname, '..', '..', 'docs', 'critters', 'eval_hook_' + process.pid + '.html');
fs.writeFileSync(hooked, html.replace(tail, "requestAnimationFrame(tick);\nwindow.__T = code => eval(code);\n}"));
const [build = 'current', bug = 'A', w0 = 1, nw = 4, secs = 90, spider = 1] = process.argv.slice(2);
(async () => {
  const br = await chromium.launch(), pg = await br.newPage();
  await pg.addInitScript(() => { let s = 1; window.__seed = x => { s = x >>> 0; }; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; window.requestAnimationFrame = () => 0; });
  pg.on('pageerror', e => process.stderr.write('pageerror ' + e.message + '\n'));
  await pg.goto('file://' + hooked);
  const res = await pg.evaluate(([build, bug, w0, nw, secs, spider]) => window.__T(`(() => { const build = ${JSON.stringify(build)}, w0 = ${w0}, nw = ${nw}, secs = ${secs}, spider = ${spider};
    const out = [];
    for (let w = w0; w < w0 + nw; w++) {
      setType('libbug'); libbugSel = ${JSON.stringify(bug)}; libbugEyes = 'd1'; libbugBend = true; libbugBuild = build === 'refnd' ? 'ref' : build;
      window.__seed(1000 + w * 7919); newWorld(); ctl = libBrain(libbugSel, env.ns); if (build === 'refnd' && ctl.danger) ctl.danger.board = null; ctxSave(WA); if (!spider) pred = null;   // same world for every build
      const A0 = WA; let wet = 0, inPit = 0, T = Math.round(secs / 0.02), t = 0; const heads = [];
      for (; t < T && WA === A0 && !A0.dead; t++) { arenaStep(); steps++; if (WA !== A0 || A0.dead) break;
        if (!env.lead) { out.push({ world: w, err: "no lead", t }); break; } const h = env.lead(ctl.reverse)[0];
        if (t % 50 === 0) heads.push([+h[0].toFixed(9), +h[1].toFixed(9)]);
        if (!onLand(h, 0.8) || placed.some(s => s[6] === 'pond' && Math.hypot(s[0] - h[0], s[1] - h[1]) < s[2] + 0.8)) wet++; if (pits.some(P => Math.hypot(P[0] - h[0], P[1] - h[1]) < P[2])) inPit++; }
      out.push({ world: w, eaten: A0.c && WA !== A0 ? A0.c.eaten : eaten, wet, inPit, ticks: t, died: A0.dead ? A0.dead.cause : null, ref: !!ctl.ref, ns: env.ns, heads });
    }
    return out; })()`), [build, bug, +w0, +nw, +secs, +spider]);
  console.log(JSON.stringify({ build, bug, w0: +w0, nw: +nw, secs: +secs, spider: +spider, worlds: res }));
  await br.close(); fs.unlinkSync(hooked);
})();
