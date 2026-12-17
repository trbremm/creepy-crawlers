// One renderer for every grown body: it draws a PLAN (docs/bodygen/grow.js), not a creature.
// drawPlan(P, plan, pose, o): P = Pyro.kit(ctx); pose = {x, y, th, bends?, legs?}; o.scale = pixels per body unit,
// o.ports = true marks where the senses (sea wash) and muscles (ember wash) sit.
(function (root) {
  'use strict';
  function drawPlan(P, plan, pose, o = {}) {
    const k = o.scale || 20, c = Math.cos(pose.th || 0), s = Math.sin(pose.th || 0), T = p => [pose.x + k * (c * p[0] - s * p[1]), pose.y - k * (s * p[0] + c * p[1])];
    const tint = root.Pyro.tint, seed = o.seed || 3, ports = !!o.ports;
    if (plan.locomotion === 'undulate') {
      const head = plan.pieces[0], sp = plan.pieces.filter(q => q.kind === 'spine'), pts = root.BodyGen.spinePoints(plan, pose.bends);
      const rad = [head.width * 0.5 * k].concat(sp.map(q => Math.max(1.2, q.width * 0.5 * k)));
      // tail fin: a fan on the last piece, as wide as its extra drag
      const n = pts.length, a = pts[n - 2], b = pts[n - 1], fin = sp[sp.length - 1].drag || 1, dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, w = 0.18 * fin * sp[0].length * 2;
      const f1 = [b[0] + dx / l * 0.3 * l - dy / l * w, b[1] + dy / l * 0.3 * l + dx / l * w], f2 = [b[0] + dx / l * 0.3 * l + dy / l * w, b[1] + dy / l * 0.3 * l - dx / l * w];
      P.curve([T(a), T(f1), T(f2)], { close: true, fill: tint('ash', 0.28), a: 0.8, w: 1.1, seed: seed + 9 });
      P.tube(pts.map(T), rad, { seed, wash: tint(o.wash || 'sea', 0.2), knots: sp.length <= 40 });
      P.ball(...T([0, 0]), head.length * 0.5 * k, { ry: Math.max(2, head.width * 0.62 * k), rot: -(pose.th || 0), seed: seed + 1, wash: tint(o.wash || 'sea', 0.26) });
      if (o.eyes) for (const side of [-1, 1])
        P.knot(...T([0.28 * head.length, side * 0.4 * head.width]), Math.max(1.4, k * head.width * 0.2));
    } else {
      const sp = plan.pieces.filter(q => q.kind === 'spine');
      plan.limbs.forEach((L, i) => {                                           // legs first, under the plates
        const ang = pose.legs ? pose.legs[i] : 0.25 * Math.sin(i * 1.7), foot = [L.hip[0] + L.length * Math.sin(ang), L.hip[1] + L.side * L.length * Math.cos(ang)];
        const knee = [(L.hip[0] + foot[0]) / 2 + 0.12 * L.length, (L.hip[1] + foot[1]) / 2 + L.side * 0.1 * L.length];
        P.leg([T(L.hip), T(knee), T(foot)], Math.max(1.2, 0.05 * k), { seed: seed + i });
      });
      for (let i = sp.length - 1; i >= 0; i--) { const q = sp[i], taper = 1 - 0.35 * Math.abs(i - (sp.length - 1) / 2) / sp.length * 2;
        P.ball(...T(q.at), q.length * 0.62 * k, { ry: q.width * k * Math.max(P.hipCover || 0, 0.56 * taper), rot: -(pose.th || 0), seed: seed + i, wash: tint(o.wash || 'clay', 0.3) }); }
    }
    if (!ports) return;
    for (const m of plan.mounts) {
      const p = T(m.at), sense = m.kind === 'sense';
      if (m.on === 'head' && m.facing != null) {                               // a tick showing where the element looks
        const far = Math.hypot(m.at[0] - plan.nose[0], m.at[1] - plan.nose[1]) > 1e-9, r0 = far ? 0 : 0.42 * (plan.pieces[0].length || 1), r1 = far ? 0 : r0 + 0.3;
        const q0 = far ? T(plan.nose) : T([plan.nose[0] + r0 * Math.cos(m.facing), plan.nose[1] + r0 * Math.sin(m.facing)]), q1 = far ? p : T([plan.nose[0] + r1 * Math.cos(m.facing), plan.nose[1] + r1 * Math.sin(m.facing)]);
        P.thread(q0, q1, { a: 0.5, w: 0.9, sag: 0, seed: seed + 40 }); P.circle(q1[0], q1[1], 2.6, { a: 0.85, w: 1, fill: tint('sea', 0.55) });
      } else P.circle(p[0], p[1], sense ? 2.6 : 3.4, { a: 0.85, w: 1, fill: tint(sense ? 'sea' : 'ember', 0.6) });
    }
  }
  root.BodyDraw = { drawPlan };
})(typeof window !== 'undefined' ? window : globalThis);
