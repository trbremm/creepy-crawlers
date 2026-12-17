<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<script src="../style/pyro.js"></script>
<script src="../style/vivarium.js"></script>
<script src="../style/inkbug.js"></script>
<script src="../arena/parts.js"></script>
<script>VBUG.load(VBUG.parts);</script>
<script src="../arena/arena.js"></script>
<script src="../terrain/adders.js"></script>
<script src="../terrain/terrain.js"></script>
<script src="world.js"></script>
<script src="floors.js"></script>
<script src="smell.js"></script>
<script src="vivland.js"></script>
<script src="draw.js"></script>
<style>html,body{margin:0;background:#16130f}canvas{display:block;width:100vw;height:100vh}</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<canvas id="c"></canvas>
      <div data-material="Island clocks" style="position:fixed;top:6px;right:10px;width:min(254px,68vw);z-index:5">Across the walking population</div>
<script>
/* A concept sketch (owner, 2026-12-09 08:23: "I want ramps connecting different chunks of the island, with cliffs, different ground
   textures, etc. Make a sketch to show you understand"). Not a simulation: a drawing of the level layout the vivarium could have.
   A few floating chunks at different heights, each with its own soil underneath; terraces on them end in cliffs; ramps join levels
   and chunks; each surface has its own ground (grass, stone, sand, mud, moss, cracked clay, water). Drawn with pyro.js + vivarium.js. */
const cv = document.getElementById('c'), g0 = cv.getContext('2d'); let g = g0;
const hn = Pyro.hn, TAU = Math.PI * 2;
let ROT = +(new URLSearchParams(location.search).get('rot') || 0.55);
function view() {
  const dpr = Math.min(2, devicePixelRatio || 1), W = cv.width = Math.round(innerWidth * dpr), H = cv.height = Math.round(innerHeight * dpr);
  const CT = Math.cos(0.9553), TT = Math.tan(0.9553);
  const RC = Math.cos(ROT), RS = Math.sin(ROT); let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;   // fit the whole island in view
  for (const C of CH) for (const z of [C.z + 2, C.z - C.depth]) for (const p of C.P) { const a = RC * p[0] + RS * p[1], b = -RS * p[0] + RC * p[1] + z * TT; a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b); }
  const sc = Math.min(W * 0.88 / (a1 - a0), H * 0.84 / (CT * (b1 - b0)));
  return { sc, ca: (a0 + a1) / 2, cb: (b0 + b1) / 2, W, H, CT, TT, RC, RS, UX: -RS, UY: RC, dpr, rot: ROT };
}
// the drawing lives in draw.js (shared with the critters toy)
let SEED = +(new URLSearchParams(location.search).get('seed') || 1), CH, RAMPS, WORLD, V, P;
function build(seed) { WORLD = VivWorld.grow(seed); ({ CH, RAMPS } = VivDraw.fromWorld(WORLD, seed)); }
build(SEED);
const inside = VivDraw.inside, pr = (x, y, z) => Vivarium.proj(V, x, y, z), dep = (x, y) => Vivarium.depth(V, x, y);
const drawChunk = (C, t) => { VivDraw.use(g, V, P, CH, RAMPS); VivDraw.drawChunk(C, t); }, ramp = (R, s) => { VivDraw.use(g, V, P, CH, RAMPS); VivDraw.ramp(R, s); };
// ---------- the live vivarium: the island is baked once per view (one layer per piece), bugs walk between the layers ----------
// Bugs: the same 24 seeing bugs as the terrain trials (shelf parts, eye ring), walking the floors engine (floors.js): stairs, bridges
// and ramps carry them between floors, they drift down off an edge when another floor lies below, and they follow food by smell (smell.js: two antennae; the
// smell carries up stairs and over bridges). The older "window" lure (a link's foot shows food near its far end) is on with ?window. Food blooms on one floor at a time; under an overhang it grows as mushrooms.
const Q = new URLSearchParams(location.search), still = Q.has('still');
let FRAME = 0, LIVE = null, ITEMS = [], BAKED = null, SKYC = null, LINKITEM = [], ZOOM = 1, PAN = [0, 0];
function startLive() {
  const rnd = ARENA.rngOf(7), T = TERRAIN;
  const fixed = Array.from({ length: +(Q.get('bugs') || 24) }, (_, i) => Object.assign(T.randomGenome(rnd, Object.assign({}, T.DEF, { allSeer: 1, startShore: 0 })), { id: i + 1, wgain: 0.5 }));
  LIVE = new VIVLAND.Vivland({ island: SEED, seed: 100 + SEED, fixed, window: Q.has('window') ? 10 : 0, smell: Q.has('nosmell') ? 0 : 1, smellG: 15, smellW: 1, smellLc: 40, smellFoot: 2.5, smellPatch: 2, shore: Q.has('shore') ? 1 : null });
  LIVE.eaten = 0; LIVE.linkN = 0;
}
function itemsOf() {          // every chunk and free ramp as a prism, put back to front by VivDraw.order
  const items = [];
  CH.forEach(C => items.push(Object.assign(VivDraw.chunkPiece(C), { key: 'c' + C.id, f: () => drawChunk(C, 0) })));
  RAMPS.forEach((R, k) => { const host = CH.find(C => inside(C.P, R[0], R[1]) && inside(C.P, R[3], R[4]) && Math.abs(R[2] - C.z) < 6 && Math.abs(R[5] - C.z) < 6);
    if (!host) items.push(Object.assign(VivDraw.rampPiece(R, CH), { key: 'r' + k, f: () => ramp(R, 700 + k * 31) })); });
  return VivDraw.order(items, V);
}
function bake() {
  V = view(); V.sc *= ZOOM; V.ca += PAN[0]; V.cb += PAN[1];
  ITEMS = itemsOf(); const mk = () => { const c = document.createElement('canvas'); c.width = V.W; c.height = V.H; return c; };
  SKYC = SKYC && SKYC.width === V.W && SKYC.height === V.H ? SKYC : mk(); g = SKYC.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, V.W, V.H); Vivarium.sky(g, V, SKY, 0);
  for (const it of ITEMS) { it.cv = mk(); g = it.cx = it.cv.getContext('2d', { willReadFrequently: true }); P = Vivarium.kit(g); it.f(); }
  g = g0; P = Vivarium.kit(g);
  // which layer a bug on region r or link L is drawn with: floors and terraces with their chunk; a link with its own layer or its host chunk
  const idx = key => ITEMS.findIndex(it => it.key === key), F = LIVE.F, nT = F.links.length - WORLD.links.length;
  LINKITEM = F.links.map((L, j) => { if (j < nT) return idx('c' + F.regs[L.a].floor); const k = j - nT, own = idx('r' + k); if (own >= 0) return own;
    return idx('c' + F.regs[L.from[2] >= L.to[2] ? L.a : L.b].floor); });
  BAKED = { rot: ROT, W: V.W, H: V.H, seed: SEED, zoom: ZOOM, pan: PAN.join() };
}
const layerOf = A => { const F = LIVE.F; if (A.link) return LINKITEM[F.links.indexOf(A.link)]; const r = F.regs[A.fall ? A.fall.id : A.reg]; return ITEMS.findIndex(it => it.key === 'c' + r.floor); };
function drawFood(f) { const z = LIVE.F.regs[f[2]].z, q = pr(f[0], f[1], z), s = V.sc, px = V.dpr;
  if (f[3]) { P.line([q, [q[0], q[1] - 0.5 * s]], { w: 1 * px, a: 0.8, seed: f[0] * 9 | 0, ends: false }); g.beginPath(); g.ellipse(q[0], q[1] - 0.5 * s, 0.35 * s, 0.2 * s, 0, Math.PI, 0); g.fillStyle = Pyro.tint('plum', 0.5); g.fill(); g.strokeStyle = Pyro.ink(0.8); g.lineWidth = px; g.stroke(); return; }
  const bloom = f[2] === LIVE.bloomReg(); g.beginPath(); g.arc(q[0], q[1] - 0.15 * s, Math.max(1.8 * px, 0.17 * s), 0, TAU); g.fillStyle = bloom ? Pyro.tint('ember', 0.85) : Pyro.tint('ochre', 0.7); g.fill(); g.strokeStyle = Pyro.ink(0.8); g.lineWidth = 0.8 * px; g.stroke(); }
function drawBug(B) {   // the critters toy's own bug drawing (docs/style/inkbug.js, from walk/web/page.html), in world metres
  const z = B.A.z; B.look = B.look || InkBug.lookOf(B.g.id * 97 + 13);
  g.save(); g.setTransform(V.sc * V.RC, V.sc * V.CT * V.RS, V.sc * V.RS, -V.sc * V.CT * V.RC, V.W / 2 - V.ca * V.sc, V.H / 2 + V.cb * V.sc * V.CT);
  g.translate(V.UX * z * V.TT, V.UY * z * V.TT);
  InkBug.bug(g, B.e, { sc: V.sc, frame: FRAME, lift: [V.UX * V.TT, V.UY * V.TT], look: B.look });
  g.restore();
}
function frame(t) {
  FRAME++;
  const Vn = view(); if (!BAKED || BAKED.rot !== ROT || BAKED.W !== Vn.W || BAKED.H !== Vn.H || BAKED.seed !== SEED || BAKED.zoom !== ZOOM || BAKED.pan !== PAN.join()) bake();
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, V.W, V.H); g.drawImage(SKYC, 0, 0);
  const per = ITEMS.map(() => ({ bugs: [], food: [] }));
  for (const B of LIVE.bugs) { const k = layerOf(B.A); if (k >= 0) per[k].bugs.push(B); }
  for (const f of LIVE.food) { const k = ITEMS.findIndex(it => it.key === 'c' + LIVE.F.regs[f[2]].floor); if (k >= 0) per[k].food.push(f); }
  ITEMS.forEach((it, k) => { g.drawImage(it.cv, 0, 0); per[k].food.forEach(drawFood); per[k].bugs.sort((a, b) => dep(b.e.pos[0], b.e.pos[1]) - dep(a.e.pos[0], a.e.pos[1])).forEach(drawBug); });
  // seeing through (owner, 2026-12-09: "we need to be able to see through barriers"): a bug hidden by a floor drawn after it shows as a faint ghost on top
  per.forEach((P, k) => P.bugs.forEach(B => { const q = pr(B.e.pos[0], B.e.pos[1], B.A.z + 0.3), x = Math.round(q[0]), y = Math.round(q[1]);
    if (x < 0 || y < 0 || x >= V.W || y >= V.H) return;
    if (ITEMS.some((it, j) => j > k && it.cx.getImageData(x, y, 1, 1).data[3] > 60)) { g.globalAlpha = 0.32; drawBug(B); g.globalAlpha = 1; } }));
  for (const C of CH) for (const L of C.levels) if (L.rainsTo !== undefined) { const U = CH[L.rainsTo]; for (let k = 0; k < 50; k++) { const u = (t * 0.08 + hn(k * 3.3)) % 1, x = L.c[0] + (hn(k) - 0.5) * 4, y = L.c[1] + (hn(k + 9) - 0.5) * 4, z = L.z + u * (U.z - U.depth * 0.4 - L.z), q = pr(x, y, z);
    g.fillStyle = Pyro.tint('sea', 0.75 * Math.sin(u * Math.PI)); g.beginPath(); g.ellipse(q[0], q[1], 1.6 * V.dpr, 3 * V.dpr, 0, 0, TAU); g.fill(); } }
  const h = LIVE.history[LIVE.history.length - 1], eat = LIVE.bugs.reduce((a, B) => a + B.food, 0), lk = LIVE.bugs.reduce((a, B) => a + B.A.st.links, 0), fl = LIVE.bugs.reduce((a, B) => a + B.A.st.falls, 0);
  P.label(`seed ${SEED}  ·  season ${LIVE.gen + 1}, ${(LIVE.t / 50).toFixed(0)} s  ·  eaten ${eat}  ·  stairs and bridges taken ${lk}  ·  drifted down ${fl}` + (h ? `  ·  last season ${h.mean.toFixed(1)} each` : ''), 16 * V.dpr, V.H - 40 * V.dpr, { size: 14 * V.dpr });
  P.label('drag: turn  ·  wheel: zoom  ·  n / p: another island  ·  q / e: turn  ·  space: pause', 16 * V.dpr, V.H - 16 * V.dpr, { size: 14 * V.dpr });
  g.globalAlpha = 1;
}
const SKY = { seed: 5, sky: null };
let paused = false, last = 0, acc = 0;
function loop(ts) { const dt = Math.min(0.1, (ts - (last || ts)) / 1000); last = ts;
  if (!paused) { acc += dt * 50 * +(Q.get('speed') || 1); let n = 0; while (acc >= 1 && n++ < 8) { LIVE.step(); acc -= 1; } if (acc > 4) acc = 0; }
  frame(ts / 1000); if (!still) requestAnimationFrame(loop); }
startLive();
if (Q.get('ticks')) for (let k = 0; k < +Q.get('ticks'); k++) LIVE.step();
requestAnimationFrame(loop);
addEventListener('keydown', e => { if (e.key === 'q') ROT -= 0.2; if (e.key === 'e') ROT += 0.2; if (e.key === ' ') paused = !paused;
  if (e.key === 'n' || e.key === 'p') { SEED = Math.max(1, SEED + (e.key === 'n' ? 1 : -1)); build(SEED); startLive(); BAKED = null; ZOOM = 1; PAN = [0, 0]; } if (still) frame(0); });
let drag = null;
cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, rot: ROT, moved: 0 }; cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => { if (!drag) return; const dx = e.clientX - drag.x; if (Math.abs(dx) > 3) { ROT = drag.rot + dx * 0.008; } });
cv.addEventListener('pointerup', () => { drag = null; });
cv.addEventListener('wheel', e => { e.preventDefault(); ZOOM = Math.max(1, Math.min(5, ZOOM * Math.exp(-e.deltaY * 0.0015)));
  if (ZOOM > 1) { const r = cv.getBoundingClientRect(), mx = (e.clientX - r.left) * V.dpr - V.W / 2, my = (e.clientY - r.top) * V.dpr - V.H / 2; PAN = [mx / V.sc * 0.3 + PAN[0] * 0.7, -my / (V.sc * V.CT) * 0.3 + PAN[1] * 0.7]; } else PAN = [0, 0]; }, { passive: false });
</script>
</body>
</html>
