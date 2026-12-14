// Grow a body from its genome: a body card (autobrain/bodies/*.body.json: what the animal senses, does and needs)
// plus a shape block (bodygen/shapes/*.shape.json: head, spine, fin, limbs, where the senses sit).
// grow(card, shape) returns a PLAN: pieces, joints, limbs, sensor mounts, and the card's ports with every element
// placed on the body. Nothing here is trained and nothing is creature-specific: the fish and the pillbug come out
// of the same rules. Adapters turn a plan into the water solver's body (water/web/water.js) or the walker
// (docs/pillbug/crawler.mjs). Loadable in the browser (window.BodyGen) and in Node (require).
(function (root) {
  'use strict';
  const TAU = 2 * Math.PI;

  function placeRing(n, cx, cy, rx, ry) {       // n mounts round an ellipse, element k facing 2 pi k / n (0 = ahead)
    return Array.from({ length: n }, (_, k) => { const a = TAU * k / n; return { at: [cx + rx * Math.cos(a), cy + ry * Math.sin(a)], facing: a }; });
  }

  function grow(card, shape) {
    const problems = [], body = card.body, S = body.segments, sp = shape.spine || {}, hd = shape.head || {};
    const plan = { format: 'body-plan', version: 1, name: shape.name || card.name, card: card.name, locomotion: body.locomotion, mirror: body.mirror,
      unit_m: shape.unit_m || 1, pieces: [], joints: [], limbs: [], mounts: [], ports: { senses: {}, actions: {} }, problems };
    const axis = sp.axis === 'mirrored' ? -1 : 1;        // which way a positive bend turns: a fact of the body, not of the card

    // ---- pieces, head first (x ahead, y left; the head frame is the body frame)
    if (body.locomotion === 'undulate') {
      const HL = hd.length, HW = hd.width, L = sp.piece_length;
      plan.pieces.push({ id: 'head', kind: 'head', at: [0, 0], dir: 0, length: HL, width: HW });
      for (let k = 0; k < S; k++) {
        const fin = k === S - 1 ? (sp.tail_fin || 1) : 1, w = HW * (1 - 0.75 * (k + 1) / S);
        plan.pieces.push({ id: 's' + k, kind: 'spine', at: [-HL / 2 - L * (k + 0.5), 0], dir: Math.PI, length: L, width: w, drag: fin });
        plan.joints.push({ id: 'j' + k, between: [k ? 's' + (k - 1) : 'head', 's' + k], at: [-HL / 2 - L * k, 0], axis });
      }
      plan.nose = [HL / 2, 0];
    } else if (body.locomotion === 'walk') {
      const per = body.legs_per_segment, pitch = sp.piece_length, W = sp.width, LEG = (shape.limbs || {}).length, len = pitch * (S - 1);
      if (per !== 2) problems.push(`walk: ${per} legs per segment; this grower places mirror pairs only`);
      for (let k = 0; k < S; k++) {
        const x = S === 1 ? 0 : len / 2 - k * len / (S - 1);
        plan.pieces.push({ id: 's' + k, kind: 'spine', at: [x, 0], dir: 0, length: pitch, width: W });
        if (k) plan.joints.push({ id: 'j' + k, between: ['s' + (k - 1), 's' + k], at: [x + pitch / 2, 0], axis, passive: true });
        for (const side of [1, -1]) plan.limbs.push({ id: `leg${plan.limbs.length}`, on: 's' + k, side, hip: [x, side * W / 2], length: LEG });
      }
      plan.nose = [len / 2 + pitch / 2, 0];
    } else problems.push(`locomotion ${body.locomotion}: no growth rule`);

    // ---- every port of the card is placed on the body, element by element
    const front = plan.nose || [0, 0], M = shape.mounts || {};
    const place = (name, port, dir) => {
      const out = Object.assign({}, port, { direction: dir, elements: [], effect: null }), m = M[name] || {};
      const add = (on, at, facing) => { const id = `${name}.${out.elements.length}`; out.elements.push(id); plan.mounts.push({ id, port: name, kind: dir, on, at, facing }); };
      if (port.at === 'joints') {
        const act = plan.joints.filter(j => !j.passive);
        if (port.size !== act.length) problems.push(`${name}: ${port.size} elements for ${act.length} driven joints`);
        act.slice(0, port.size).forEach(j => add(j.id, j.at, null));
      } else if (port.at === 'legs') {
        if (port.size !== plan.limbs.length) problems.push(`${name}: ${port.size} elements for ${plan.limbs.length} legs`);
        plan.limbs.slice(0, port.size).forEach(l => add(l.id, l.hip, l.side * Math.PI / 2));
      } else if (port.code === 'ring') {
        if (m.rays) m.rays.forEach(r => add('head', [front[0] + r.reach * Math.cos(r.angle), front[1] + r.reach * Math.sin(r.angle)], r.angle));
        else { const r = m.radius != null ? m.radius : 0; placeRing(port.size, front[0], front[1], r, r).forEach(p => add('head', p.at, p.facing)); }
        if (m.rays && m.rays.length !== port.size) problems.push(`${name}: ${m.rays.length} rays for ${port.size} elements`);
      } else if (port.code === 'pair') {
        const a = m.ahead || 0, s = m.side || 0.1;
        add('head', [front[0] + a, s], Math.PI / 2); add('head', [front[0] + a, -s], -Math.PI / 2);
      } else {                                       // dip or arrow: one mount
        const at = port.at === 'head' ? front : [0, 0]; add(port.at === 'head' ? 'head' : 'body', at, port.code === 'arrow' ? 0 : null);
      }
      if (body.mirror === 'left-right' && port.code === 'pair' && out.elements.length !== 2) problems.push(`${name}: a mirror pair needs two mounts`);
      return out;
    };
    for (const [k, p] of Object.entries(card.senses || {})) plan.ports.senses[k] = place(k, p, 'sense');
    for (const [k, p] of Object.entries(card.actions || {})) plan.ports.actions[k] = place(k, p, 'action');
    return plan;
  }

  // Ports the brain was built for against ports the body grew: every mismatch in words. Empty = they fit.
  function match(bodyPorts, brainPorts) {
    const bad = [];
    for (const dir of ['senses', 'actions']) {
      const B = bodyPorts[dir] || {}, N = brainPorts[dir] || {};
      for (const k of Object.keys(N)) {
        if (!B[k]) { bad.push(`${dir}.${k}: the brain expects it, the body has none`); continue; }
        for (const f of ['code', 'size']) if (B[k][f] !== N[k][f]) bad.push(`${dir}.${k}.${f}: brain ${N[k][f]}, body ${B[k][f]}`);
        if (B[k].range[0] !== N[k].range[0] || B[k].range[1] !== N[k].range[1]) bad.push(`${dir}.${k}.range: brain ${N[k].range}, body ${B[k].range}`);
      }
      for (const k of Object.keys(B)) if (!N[k] && !B[k].optional) bad.push(`${dir}.${k}: the body has it, the brain does not use it`);
    }
    return bad;
  }

  // ---- adapters: the plan as the physics bodies the project already has
  function waterBody(plan, WATER) {                // water.Body: head + one chain; the joint axis turns the bend command
    const sp = plan.pieces.filter(p => p.kind === 'spine'), head = plan.pieces[0], ax = plan.joints.map(j => j.axis);
    const b = new WATER.Body([{ anchor: plan.joints[0].at.slice(), dir: Math.PI, n: sp.length, L: sp[0].length }], head.length, head.width, 1.0, [sp.map(p => p.drag)]);
    const raw = b.step.bind(b);
    b.step = bends => raw([Array.from(bends[0], (v, k) => ax[k] * v)]);
    b.plan = plan; return b;
  }
  function walker(plan, Crawler) {                 // crawler.mjs Crawler with the plan's hips
    const w = new Crawler(plan.limbs.length, 1);
    w.hip = plan.limbs.map(l => l.hip.slice()); w.side = plan.limbs.map(l => l.side); w.reset(); w.plan = plan; return w;
  }

  // pose of every spine joint in the body frame for a set of bends (for drawing)
  function spinePoints(plan, bends) {
    const pts = [plan.joints.length ? plan.joints[0].at.slice() : [0, 0]]; let a = Math.PI, p = pts[0].slice();
    plan.pieces.filter(q => q.kind === 'spine').forEach((q, k) => { a += (bends ? bends[k] * plan.joints[k].axis : 0); p = [p[0] + q.length * Math.cos(a), p[1] + q.length * Math.sin(a)]; pts.push(p.slice()); });
    return pts;
  }

  const api = { grow, match, waterBody, walker, spinePoints };
  root.BodyGen = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
