/* floors.js: the vivarium's walking engine. It turns a grown island (VivWorld.grow) into places a bug can stand on.
   No drawing, so the same file runs in the page and under node (docs/vivarium/run_node.js).

   REGIONS   every floor and every raised terrace is a flat region: an outline (radius per angle) at one height.
             Ponds are holes in their floor (a bug cannot walk into water); a terrace on a floor is a wall seen from that floor.
   LINKS     the world's stairs, ramps and bridges, plus each terrace's ramp, are strips (foot, head, width). A bug whose step lands on
             the first 2 m of a strip, moving up it, is on the link: its height follows the strip and it can only leave at the two ends.
   EDGES     walking off a region's outline: if another region lies below that spot, the bug drifts down to it, slowly (dreamy, 2 m/s,
             it cannot steer much while falling); over the void the edge is a wall (the step does not happen).
   SENSES    a bug sees food only on its own region (on a link: on both ends'); its danger ring (the terrain arena's shore sense)
             sees the outline points of its region near it: drops, cliffs of terraces, pond rims, but not the heads of links.
   SHADE     a spot is shaded when a region hangs over it (cool ground); food reports it so the page can draw mushrooms there.
   One engine for the critters to stand on, written to follow the plan of 2026-12-09 (log 0816 and the vivarium entry). */
(function (root) {
  'use strict';
  const TAU = Math.PI * 2;
  const WW = typeof module !== 'undefined' ? require('./world.js') : root.VivWorld;
  const { radAt } = WW;

  function make(world, o = {}) {
    o = Object.assign({ slide: true, edge: 0.35, drop: true, fallV: 0.04, fallSteer: 0.25, footLen: 2.0, stairSlow: 0.7 }, o);
    const regs = [], links = [];
    for (const F of world.floors) regs.push({ id: regs.length, base: !!F.base, floor: F.id, kind: 'floor', c: F.c, z: F.z, rad: F.rad, R: F.R, ground: F.ground, ponds: [], terr: [] });
    for (const F of world.floors) for (const T of F.levels) {
      const P = regs[F.id];
      if (T.kind === 'pond') P.ponds.push(T);
      if (T.kind === 'terrace') { const r = { id: regs.length, floor: F.id, kind: 'terrace', c: T.c, z: T.z, rad: T.rad, R: T.R, ground: T.ground, ponds: [], terr: [], on: F.id };
        regs.push(r); P.terr.push(r.id); links.push({ a: F.id, b: r.id, kind: 'ramp', from: T.ramp.from, to: T.ramp.to, w: T.ramp.w }); }
    }
    for (const L of world.links) links.push({ a: L.a, b: L.b, kind: L.kind, from: L.from, to: L.to, w: L.w });
    const zR = (r, x, y) => r.base && o.z0 ? o.z0(x, y) : r.z;    // a region's height at (x, y): flat floors, or the base island's own ground
    if (o.z0) for (const L of links) { if (regs[L.a].base) L.from = [L.from[0], L.from[1], o.z0(L.from[0], L.from[1])]; if (regs[L.b].base) L.to = [L.to[0], L.to[1], o.z0(L.to[0], L.to[1])]; }
    for (const L of links) { L.dx = L.to[0] - L.from[0]; L.dy = L.to[1] - L.from[1]; L.len = Math.hypot(L.dx, L.dy) || 1; L.ux = L.dx / L.len; L.uy = L.dy / L.len; }
    const inOutline = (r, x, y, m = 0) => { const dx = x - r.c[0], dy = y - r.c[1]; return Math.hypot(dx, dy) < radAt(r.rad, Math.atan2(dy, dx)) - m; };
    const walkable = (r, x, y) => r.base && o.walk0 ? o.walk0(x, y) : inOutline(r, x, y, o.edge) && !r.ponds.some(W => inOutline(W, x, y, -0.3)) && !r.terr.some(k => inOutline(regs[k], x, y, -0.3));
    const local = (L, x, y) => { const px = x - L.from[0], py = y - L.from[1]; return [(px * L.ux + py * L.uy) / L.len, -px * L.uy + py * L.ux]; };   // u in [0,1] along, off across
    const ptAt = (L, u, off) => [L.from[0] + L.dx * u - L.uy * off, L.from[1] + L.dy * u + L.ux * off];
    // the region under (x, y) below height z (highest first): where a bug that walks off an edge lands
    const below = (x, y, z) => { let best = null; for (const r of regs) if (zR(r, x, y) < z - 0.8 && walkable(r, x, y) && (!best || zR(r, x, y) > zR(best, x, y))) best = r; return best; };
    const shadeAt = (x, y, z) => regs.some(r => r.z > z + 3 && inOutline(r, x, y));
    // danger points of each region: its outline (where a link starts on it, left out), pond rims, terrace walls; 0.6 m apart
    // (no danger where a link touches the region: along the whole strip of every link with an end on it, plus 2.4 m round its ends)
    const segD = (L, x, y) => { const px = x - L.from[0], py = y - L.from[1], dx = L.to[0] - L.from[0], dy = L.to[1] - L.from[1], l2 = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, (px * dx + py * dy) / l2)); return Math.hypot(px - t * dx, py - t * dy); };
    for (const r of regs) { const pts = [], LS = links.filter(L => L.a === r.id || L.b === r.id), ring = (q, out) => { const n = Math.max(12, Math.round(TAU * q.R / 0.6));
        for (let i = 0; i < n; i++) { const a = i / n * TAU, rr = radAt(q.rad, a) + (out ? 0.3 : 0), x = q.c[0] + rr * Math.cos(a), y = q.c[1] + rr * Math.sin(a);
          if (!LS.some(L => segD(L, x, y) < L.w / 2 + 1.2 || Math.hypot(L.from[0] - x, L.from[1] - y) < 2.4 || Math.hypot(L.to[0] - x, L.to[1] - y) < 2.4)) pts.push([x, y, 1]); } };
      ring(r, false); for (const W of r.ponds) ring(W, true); for (const k of r.terr) ring(regs[k], true); r.danger = pts; }

    // a walker: { reg, link: null | L, u, z, fall: null | target region }
    function place(rnd, regId) {
      const r = regs[regId ?? 0];
      for (let k = 0; k < 4000; k++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * r.R * 1.2, x = r.c[0] + d * Math.cos(a), y = r.c[1] + d * Math.sin(a);
        if (walkable(r, x, y) && walkable(r, x + 1.5, y) && walkable(r, x - 1.5, y) && walkable(r, x, y + 1.5) && walkable(r, x, y - 1.5)) return [x, y]; }
      return r.c.slice();
    }
    const spawn = (rnd, regId) => { const p = place(rnd, regId); return { reg: regId ?? 0, link: null, u: 0, z: zR(regs[regId ?? 0], p[0], p[1]), fall: null, pos: p, st: { slid: 0, blocked: 0, links: 0, falls: 0, visits: {} } }; };

    // move a walker from old to new (x, y): returns the allowed (x, y) and updates its region, link and height
    function move(A, old, nw) {
      let [x, y] = nw; const d = [x - old[0], y - old[1]];
      if (A.fall) {                                             // drifting down: little steering
        x = old[0] + o.fallSteer * d[0]; y = old[1] + o.fallSteer * d[1];
        if (!walkable(A.fall, x, y)) { x = old[0]; y = old[1]; }
        A.z -= o.fallV; const zl = zR(A.fall, x, y); if (A.z <= zl) { A.z = zl; A.reg = A.fall.id; A.fall = null; A.st.visits[A.reg] = (A.st.visits[A.reg] || 0) + 1; }
        return [x, y];
      }
      if (A.link) {
        const L = A.link; let [u, off] = local(L, x, y); const half = L.w / 2;
        if (Math.abs(off) > half) off = Math.sign(off) * half;
        if (L.kind === 'stairs' || L.kind === 'ramp') { const [u0] = local(L, ...old), climb = (u - u0) * (L.to[2] - L.from[2]); if (climb > 0) u = u0 + (u - u0) * o.stairSlow; }
        const leave = (rid, p) => { const r = regs[rid]; if (!walkable(r, p[0], p[1])) return false; A.link = null; A.reg = rid; A.z = zR(r, p[0], p[1]); A.st.links++; A.st.visits[rid] = (A.st.visits[rid] || 0) + 1; return true; };
        if (u < 0) { const p = ptAt(L, u, off); if (leave(L.a, p)) return p; u = 0; }
        if (u > 1) { const p = ptAt(L, u, off); if (leave(L.b, p)) return p; u = 1; }
        A.u = u; A.z = L.from[2] + (L.to[2] - L.from[2]) * u; return ptAt(L, u, off);
      }
      const r = regs[A.reg];
      // stepping onto the foot of a link (either end), moving into it
      for (const L of links) { if (L.a !== r.id && L.b !== r.id) continue;
        const [u, off] = local(L, x, y), [u0] = local(L, old[0], old[1]), fl = o.footLen / L.len;
        if (Math.abs(off) > L.w / 2) continue;
        if (L.a === r.id && u > 0 && u < fl && u > u0) { A.link = L; A.u = u; return ptAt(L, u, off); }
        if (L.b === r.id && u < 1 && u > 1 - fl && u < u0) { A.link = L; A.u = u; return ptAt(L, u, off); } }
      if (walkable(r, x, y)) return [x, y];
      // off the outline: drift down if something lies below, else a wall
      if (o.drop && !inOutline(r, x, y, o.edge) && !r.ponds.some(W => inOutline(W, x, y, -0.3))) { const b = below(x, y, r.z);
        if (b && b.id !== r.id) { A.fall = b; A.st.falls++; return [x, y]; } }
      // a wall: slide along it (keep the part of the step that stays on the region), as a body pressed on a wall does
      if (o.slide) for (const q of [[x, old[1]], [old[0], y]]) if (walkable(r, q[0], q[1])) { A.st.slid++; return q; }
      A.st.blocked++; return old.slice();
    }
    // the base floor moved by the caller's own ground rules: only check whether the step went onto a link's foot
    function enter(A, old, nw) { const r = regs[A.reg]; const [x, y] = nw;
      for (const L of links) { if (L.a !== r.id && L.b !== r.id) continue; const [u, off] = local(L, x, y), [u0] = local(L, old[0], old[1]), fl = o.footLen / L.len;
        if (Math.abs(off) > L.w / 2) continue;
        if ((L.a === r.id && u > 0 && u < fl && u > u0) || (L.b === r.id && u < 1 && u > 1 - fl && u < u0)) { A.link = L; A.u = u; A.z = L.from[2] + (L.to[2] - L.from[2]) * u; return ptAt(L, u, off); } }
      A.z = zR(r, x, y); return null; }
    const zOf = A => A.z;
    const dangerNear = (A, x, y, R) => { const rs = A.link ? [A.link.a, A.link.b] : [A.fall ? A.fall.id : A.reg], out = [];
      for (const id of rs) for (const p of regs[id].danger) if (Math.abs(p[0] - x) < R && Math.abs(p[1] - y) < R) out.push(p); return out; };
    const sees = (A, regId) => A.link ? (regId === A.link.a || regId === A.link.b) : regId === (A.fall ? A.fall.id : A.reg);
    const area = r => { let s = 0; for (let i = 0; i < r.rad.length; i++) s += r.rad[i] ** 2; return 0.5 * s * TAU / r.rad.length; };
    return { regs, links, zR, enter, walkable, inOutline, below, shadeAt, place, spawn, move, zOf, dangerNear, sees, area, o };
  }
  const api = { make };
  if (typeof module !== 'undefined') module.exports = api; else root.VivFloors = api;
})(typeof window !== 'undefined' ? window : globalThis);
