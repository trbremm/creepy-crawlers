// Check 0: the bodies grown from the genome equal the hand bodies, and the grown fish lives the hand fish's day.
//   node bodygen/check.cjs        (exit 1 on any difference)
const L = require('./lab.cjs'); const { WA, BG } = L; let bad = 0; const say = (ok, m) => { console.log((ok ? 'ok   ' : 'FAIL ') + m); if (!ok) bad++; };
(async () => {
  const card = L.json('autobrain/bodies/fish.body.json'), shape = L.json('bodygen/shapes/fish.shape.json'), plan = BG.grow(card, shape);
  say(plan.problems.length === 0, `fish plan grows without problems (${plan.problems.join('; ') || 'none'}); ${plan.pieces.length} pieces, ${plan.joints.length} joints, ${plan.mounts.length} mounts`);
  const hand = WA.fish(12), grown = BG.waterBody(plan, WA); let d = 0;
  hand.shape().forEach((p, i) => { const q = grown.shape()[i]; d = Math.max(d, Math.abs(p[0][0] - q[0][0]), Math.abs(p[0][1] - q[0][1]), Math.abs(p[2] - q[2]), Math.abs(p[3] - q[3])); });
  say(d === 0 && hand.shape().length === grown.shape().length, `grown fish pieces = water.fish(12) (max difference ${d})`);
  say(BG.match(plan.ports, { senses: card.senses, actions: card.actions }).length === 0, 'fish: body ports fit the brain ports of the same card');
  let same = true; const eats = [];
  for (const i of [1, 2, 3]) for (const w of [5000, 5001]) {
    const num = { amp: card.numbers.wave_amp, gain: card.numbers.steer_gain };
    const a = L.day(WA.fish(12), new L.GenomeBrain(card, L.mixOf(i), num), w), b = L.day(BG.waterBody(plan, WA), new L.GenomeBrain(card, L.mixOf(i), num), w);
    eats.push(`${a.eaten}/${b.eaten}`); if (a.eaten !== b.eaten || a.dist !== b.dist) same = false; }
  say(same, `grown fish eats what the hand fish eats, 3 mixes x 2 worlds (hand/grown: ${eats.join(' ')})`);
  // GenomeBrain against water.js FishBrain (hand glue, 12 joints): same bends
  { const sp = Object.assign({ muscle: 'hand' }, L.mixOf(1)), a = new WA.FishBrain(sp, 12), b = new L.GenomeBrain(card, L.mixOf(1), { amp: WA.WC.AMP, gain: WA.WC.GS }); let e = 0;
    const rnd = L.mulberry32(3); for (let t = 0; t < 300; t++) { const eye = Array.from({ length: 12 }, () => rnd() < 0.2 ? rnd() : 0); const x = a.step(eye)[0], y = b.step(eye); x.forEach((v, j) => e = Math.max(e, Math.abs(v - y[j]))); }
    say(e === 0, `genome brain = water.js FishBrain on 300 random eye frames (max bend difference ${e})`); }
  // a brain built for another body is refused before it runs
  { const c9 = JSON.parse(JSON.stringify(card)); c9.body.segments = 9; c9.actions.bends.size = 9; const p9 = BG.grow(c9, shape), m = BG.match(p9.ports, { senses: card.senses, actions: card.actions });
    say(m.length === 1 && /bends.size/.test(m[0]), `a 12-joint brain on a 9-joint body is refused: ${m.join('; ')}`);
    const half = BG.grow(Object.assign({}, card, { body: Object.assign({}, card.body, { segments: 9 }) }), shape);
    say(half.problems.length === 1, `a card whose bends port disagrees with its segments is caught at growth: ${half.problems.join('; ')}`); }
  // pillbug: the walker's hips
  const pc = L.json('autobrain/bodies/pillbug.body.json'), ps = L.json('bodygen/shapes/pillbug.shape.json'), pp = BG.grow(pc, ps);
  const { Crawler } = await import('../docs/pillbug/crawler.mjs'); const hw = new Crawler(14, 0.95), gw = BG.walker(pp, Crawler); let dh = 0;
  hw.hip.forEach((h, i) => { dh = Math.max(dh, Math.abs(h[0] - gw.hip[i][0]), Math.abs(h[1] - gw.hip[i][1]), Math.abs(hw.side[i] - gw.side[i])); });
  say(pp.problems.length === 0, `pillbug plan grows without problems (${pp.problems.join('; ') || 'none'}); ${pp.limbs.length} legs, ${pp.mounts.length} mounts over ${Object.keys(pp.ports.senses).length} senses and ${Object.keys(pp.ports.actions).length} actions`);
  say(dh < 1e-12 && hw.hip.length === gw.hip.length, `grown pillbug hips = new Crawler(14, 0.95) (max difference ${dh.toExponential(1)})`);
  { const act = Array.from({ length: 14 }, (_, i) => [Math.sin(i), Math.cos(i)]); let e = 0; for (let t = 0; t < 200; t++) { hw.step(act.map(a => [a[0] * Math.sin(t / 5), a[1] * Math.cos(t / 7)])); gw.step(act.map(a => [a[0] * Math.sin(t / 5), a[1] * Math.cos(t / 7)])); e = Math.max(e, Math.abs(hw.pos[0] - gw.pos[0]), Math.abs(hw.pos[1] - gw.pos[1]), Math.abs(hw.th - gw.th)); }
    say(e < 1e-9, `grown pillbug walks as the hand walker on 200 ticks of the same leg commands (max pose difference ${e.toExponential(1)})`); }
  say(BG.match(pp.ports, { senses: pc.senses, actions: pc.actions }).length === 0, 'pillbug: body ports fit the brain ports of the same card');
  process.exit(bad ? 1 : 0);
})();
