/* docs/energy/page.js: the live view (each creature's brain as balls and threads, a recorded twin run replayed as a burnt glow) and the
   tables, all from window.ENERGY (energy/export_site.py). Drawn with the shared pyrography kit (docs/style/pyro.js). */
(function () {
'use strict';
const E = window.ENERGY, cv = document.getElementById('cv'), g = cv.getContext('2d'), P = Pyro.kit(g);
const VW = 640, VH = 470;
const L = {
  fly: { nodes: { eyeH: [70, 110, 'eye, level ring'], eyeH_norm: [175, 110, 'normalizer'], lean: [285, 110, 'lean'], level: [385, 110, 'level'], steady: [485, 110, 'steady'],
                  turn: [340, 222, 'turn'], eyeV: [70, 340, 'eye, upright ring'], eyeV_norm: [175, 340, 'normalizer'], climb: [300, 340, 'climb'], body: [575, 300, 'wings + body'] },
         edges: [['eyeH', 'eyeH_norm', null], ['eyeH_norm', 'lean', 'bear_h->eh'], ['lean', 'level', 'bear_h->lean'], ['level', 'steady', 'bear_h->level'], ['steady', 'body', 'bear_h->steady'],
                 ['eyeH_norm', 'turn', 'bear_h->eh'], ['turn', 'body', 'bear_h->turn'], ['eyeV', 'eyeV_norm', null], ['eyeV_norm', 'climb', 'bear_v->ev'], ['climb', 'body', 'bear_v->climb']],
         port: { eh: ['eyeH_norm'], ev: ['eyeV_norm'], lean: ['lean'], level: ['level'], steady: ['steady'], climb: ['climb'], turn: ['turn'], state: ['body'] },
         src: ['eh', 'ev', 'lean', 'level', 'steady', 'climb', 'turn'], srcName: { eh: 'eye arrow', ev: 'upright eye arrow' }, tick: 1, unit: 'ms' },
  biped: { nodes: { clock0: [85, 110, 'left leg clock'], clock1: [85, 350, 'right leg clock'], place: [245, 110, 'placement'], mark: [245, 350, 'mark'], swing: [385, 110, 'swing leg'],
                    knee: [385, 350, 'knees'], stance: [500, 230, 'stance leg'], body: [585, 380, 'body'] },
           edges: [['clock0', 'swing', null], ['clock1', 'swing', null], ['mark', 'place', null], ['place', 'swing', 'pitch->place'], ['place', 'stance', 'pitch->place'], ['swing', 'stance', null],
                   ['swing', 'body', null], ['knee', 'body', null], ['stance', 'body', 'pitch->stance']],
           port: { place: ['place'], swing: ['swing'], knee: ['knee'], stance: ['stance'], mark: ['mark'], clocks: ['clock0', 'clock1'], state: ['body'] },
           src: ['place', 'swing', 'knee', 'stance'], srcName: {}, tick: 2, unit: 'ms' },
  bug: { nodes: { eye: [80, 140, 'eye ring'], eye_mirror: [80, 310, 'mirror eye'], steer: [215, 225, 'steer'], cord: [350, 225, 'cord'], clock: [215, 400, 'clock'], wave: [350, 400, 'wave'],
                  legL: [480, 150, 'left legs'], legR: [480, 310, 'right legs'], body: [585, 230, 'body'] },
         edges: [['eye', 'steer', 'bear->eye'], ['eye_mirror', 'steer', null], ['steer', 'cord', 'bear->steer'], ['cord', 'legL', 'bear->cordmid'], ['cord', 'legR', 'bear->cordmid'], ['clock', 'wave', null],
                 ['wave', 'legL', null], ['wave', 'legR', null], ['legL', 'body', null], ['legR', 'body', null]],
         port: { eye: ['eye', 'eye_mirror'], steer: ['steer'], cord: ['cord'], legs: ['legL', 'legR'], state: ['body'] },
         src: ['eye', 'steer'], srcName: { eye: 'eye arrow' }, tick: 50, unit: 'ms' },
};
const NAME = { fly: 'fruit fly', biped: 'biped', bug: 'seeing bug' };
let C = 'fly', G = null, S = null, t = 0, playing = true, speed = 1, pick = null, hover = null;
const gnum = k => k.match(/[0-9.]+/g).map(Number), groups = c => Object.keys(E[c].groups).sort((a, b) => { const x = gnum(a), y = gnum(b); return x[0] - y[0] || (x[1] || 0) - (y[1] || 0); });
const gname = k => k.startsWith('m') ? (k === 'm0.5' ? '½×' : k.slice(1) + '×') : k.replace('ns', '').replace('_N', ' segs, eye ') + '';
function curvesFor(c, k) {
  const cu = E[c].curves || {}; if (cu[k]) return cu[k];
  const ks = Object.keys(cu); if (!ks.length) return null;
  const v = parseFloat(k.replace(/[^0-9.]/g, '')) || 1; ks.sort((a, b) => Math.abs(parseFloat(a.slice(1)) - v) - Math.abs(parseFloat(b.slice(1)) - v)); return cu[ks[0]];
}
function buttons() {
  const mr = document.getElementById('mrow'), sr = document.getElementById('srow');
  mr.innerHTML = `<span>${C === 'bug' ? 'Body, eye' : 'Density'}</span>`; sr.innerHTML = '<span>Nudge</span>';
  const ks = groups(C); if (!ks.includes(G)) G = ks.includes('m1') ? 'm1' : ks.find(k => k.startsWith('ns8_N12')) || ks[0];
  ks.forEach(k => { const b = document.createElement('button'); b.textContent = gname(k); b.className = k === G ? 'on' : ''; b.onclick = () => { G = k; t = 0; buttons(); }; mr.appendChild(b); });
  const L0 = L[C]; if (!L0.src.includes(S)) S = L0.src[0];
  L0.src.forEach(s => { const b = document.createElement('button'); b.textContent = L0.srcName[s] || s; b.className = s === S ? 'on' : ''; b.onclick = () => { S = s; t = 0; buttons(); }; sr.appendChild(b); });
}
document.querySelectorAll('[data-c]').forEach(b => b.onclick = () => { C = b.dataset.c; document.querySelectorAll('[data-c]').forEach(x => x.classList.toggle('on', x === b)); t = 0; pick = null; buttons(); });
document.querySelectorAll('[data-v]').forEach(b => b.onclick = () => { speed = +b.dataset.v; document.querySelectorAll('[data-v]').forEach(x => x.classList.toggle('on', x === b)); });
document.getElementById('go').onclick = e => { playing = !playing; e.target.textContent = playing ? 'pause' : 'play'; };

let W = 0, H = 0, sc = 1, ox = 0, oy = 0;
function resize() {
  const r = cv.getBoundingClientRect(), d = window.devicePixelRatio || 1; W = r.width; H = r.height; cv.width = Math.round(W * d); cv.height = Math.round(H * d);
  sc = Math.min(W / VW, H / VH); ox = (W - VW * sc) / 2; oy = (H - VH * sc) / 2; g.setTransform(d, 0, 0, d, 0, 0);
}
new ResizeObserver(resize).observe(cv); resize();
const toV = (x, y) => [(x - ox) / sc, (y - oy) / sc];
cv.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(), [x, y] = toV(e.clientX - r.left, e.clientY - r.top); hover = near(x, y); });
cv.addEventListener('pointerdown', e => { const r = cv.getBoundingClientRect(), [x, y] = toV(e.clientX - r.left, e.clientY - r.top); pick = near(x, y) || pick; });
function near(x, y) { let best = null, bd = 34; for (const [k, n] of Object.entries(L[C].nodes)) { const d = Math.hypot(n[0] - x, n[1] - y); if (d < bd) { bd = d; best = k; } } return best; }

const fmt = (v, d = 2) => v == null ? '–' : (Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(d));
function stats(k) {
  const v = E[C].groups[G].vols[k]; if (!v) return k === 'body' ? 'The body: the glow is how differently the two copies move (velocity, attitude, joint angles).' : '';
  return `<b>${L[C].nodes[k][2]}</b>: energy ${fmt(v.energy, 3)}, saturated ${fmt(100 * v.sat, 0)}%, silent ${fmt(100 * v.sil, 0)}%, ρ ${fmt(v.rho)}, settles in ${fmt(v.tau, 1)} ticks` + (v.dc != null ? `, DC gain ${fmt(v.dc)}` : '');
}

function draw() {
  const L0 = L[C], D = E[C].groups[G], cu = curvesFor(C, G), cur = cu && cu[S];
  P.ground(Math.ceil(W), Math.ceil(H), 3); g.save(); g.translate(ox, oy); g.scale(sc, sc);
  const T = cur ? cur.state.length : 1, tt = Math.min(T - 1, Math.floor(t));
  const val = {}; let bodyMax = 1e-9;
  if (cur) { for (const [p, ns] of Object.entries(L0.port)) if (cur[p]) ns.forEach(n => { val[n] = (val[n] || 0) + cur[p][tt] / ns.length; });
    bodyMax = Math.max(...cur.state, 1e-9); val.body = cur.state[tt] / bodyMax; }
  HyperReceiver.sample(()=>Object.keys(L0.nodes).map(k=>val[k]||0));
  // threads: thickness = bits of the target's direction reaching the destination port
  L0.edges.forEach(([a, b, mi], i) => {
    const A = L0.nodes[a], B = L0.nodes[b], bits = mi && D.mi[mi] != null ? D.mi[mi] : null, w = bits == null ? 0.9 : 0.8 + 1.6 * bits;
    P.thread([A[0], A[1]], [B[0], B[1]], { seed: i + 3, w, a: 0.55, sag: 6 });
    const glow = Math.min(1, Math.max(val[a] || 0, val[b] || 0));
    if (glow > 0.02) P.thread([A[0], A[1]], [B[0], B[1]], { seed: i + 3, w: w + 4 * glow, col: Pyro.tint('ember', 0.15 + 0.45 * glow), sag: 6 });
    if (bits != null) P.label(fmt(bits, 1) + ' bits', (A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 20, { size: 11, align: 'center', a: 0.6 });
  });
  // volumes
  Object.entries(L0.nodes).forEach(([k, n], i) => {
    const [x, y, name] = n, v = D.vols[k], r = k === 'body' ? 26 : 21, gv = Math.min(1.5, val[k] || 0);
    if (gv > 0.01) P.smudge(x, y, r + 26 * Math.sqrt(gv), r + 26 * Math.sqrt(gv), { tint: 'ember', a: 0.2 + 0.4 * Math.min(1, gv) });
    if (v) {
      const tau = Math.min(v.tau ?? 1, 200), rr = r + 5 + 7 * Math.log2(1 + tau);
      g.setLineDash([3, 4]); P.circle(x, y, rr, { seed: 40 + i, w: 1, a: 0.45 }); g.setLineDash([]);
      P.ball(x, y, r, { seed: 7 + i, n: Math.round(8 + 520 * Math.sqrt(v.energy || 0)), wash: v.sil > 0.5 ? Pyro.tint('ash', 0.12) : null });
      if (v.sat > 0.03) { g.save(); g.beginPath(); g.arc(x, y, r - 1, 0, 7); g.clip(); P.hatch(x - r, y - r, 2 * r, 2 * r, { gap: 7 - 4 * Math.min(1, v.sat), seed: i, a: 0.3 + 0.5 * v.sat }); g.restore(); }
    } else { P.ball(x, y, r, { seed: 7 + i, n: 60 }); P.stipple(x, y, r * 0.6, { seed: 3, n: 30 }); }
    if (k === pick || k === hover) P.circle(x, y, r + 3, { seed: 99, w: 2, a: 0.9 });
    P.label(name, x, y + r + 16, { size: 13, align: 'center' });
  });
  P.label(`${NAME[C]}, ${gname(G)}`, 14, 24, { size: 16, bold: true });
  if (cur) { P.label(`nudge: ${L0.srcName[S] || S}, tick ${tt} (${(tt * L0.tick).toFixed(0)} ${L0.unit})`, 14, 44, { size: 13, a: 0.7 }); }
  g.restore();
  const sc2 = D.score, sline = C === 'fly' ? `fruit ${fmt(sc2.eaten, 1)} per 20 s, crashes ${fmt(sc2.crashes, 1)}` : C === 'biped' ? `walking 0.4 m/s asked: ${fmt(sc2.speed, 2)} m/s, falls ${fmt(sc2.fell, 2)}` : `food ${fmt(sc2.eaten, 1)} per minute`;
  document.getElementById('r1').innerHTML = `${NAME[C]} at ${gname(G)} (${D.n} runs): ${sline}. Body forgets a nudge at ${L0.srcName[S] || S} with half-life ${fmt(D.forget[S] && D.forget[S].half, 0)} ticks.`;
  document.getElementById('r2').innerHTML = stats(pick || hover || 'body') || '';
}
function loop() { if (playing) { const cu = curvesFor(C, G); const T = cu && cu[S] ? cu[S].state.length : 1; t += 0.5 * speed; if (t > T + 30) t = 0; } draw(); requestAnimationFrame(loop); }
buttons(); requestAnimationFrame(loop);

// ---------------------------------------------------------------- tables
const th = s => `<th class="n">${s}</th>`, td = (v, d) => `<td class="n">${fmt(v, d)}</td>`;
function volTable(c) {
  const ks = groups(c), vols = Object.keys(E[c].groups[ks[0]].vols);
  let h = `<div class="scroll"><table><tr><th>volume</th><th>measure</th>${ks.map(k => th(gname(k))).join('')}</tr>`;
  vols.forEach(v => {
    [['energy', 'energy', 3], ['sat', 'saturated', 2], ['sil', 'silent', 2], ['tau', 'settles (ticks)', 1], ['dc', 'DC gain', 2]].forEach(([f, nm, d], j) => {
      if (f === 'dc' && E[c].groups[ks[0]].vols[v].dc == null) return;
      h += `<tr>${j === 0 ? `<td rowspan="${E[c].groups[ks[0]].vols[v].dc == null ? 4 : 5}"><b>${v}</b></td>` : ''}<td>${nm}</td>${ks.map(k => td(E[c].groups[k].vols[v][f], d)).join('')}</tr>`;
    });
  });
  return h + '</table></div>';
}
function rowTable(c, title, get, cols, d = 2) {
  const ks = groups(c);
  return `<div class="scroll"><table><tr><th>${title}</th>${ks.map(k => th(gname(k))).join('')}</tr>` + cols.map(col => `<tr><td>${col}</td>${ks.map(k => td(get(E[c].groups[k], col), d)).join('')}</tr>`).join('') + '</table></div>';
}
function findings() {
  const F = window.ENERGY_TEXT || {}; let h = '';
  ['fly', 'biped', 'bug'].forEach(c => {
    if (!E[c]) return; const g0 = E[c].groups[groups(c)[0]];
    h += `<h3 id="${c}">${NAME[c][0].toUpperCase() + NAME[c].slice(1)}</h3>` + (F[c] || '');
    h += `<details><summary>Per volume: energy, saturated and silent shares, settling time, DC gain</summary>${volTable(c)}</details>`;
    h += rowTable(c, 'bits about the target reaching the port', (G0, k) => G0.mi[k], Object.keys(g0.mi), 2);
    if (g0.join) h += rowTable(c, 'join error (|delivered − exact sum| / |sum|)', (G0, k) => G0.join[k].err, Object.keys(g0.join), 2);
    h += rowTable(c, 'twin run: half-life of the body\'s difference (ticks)', (G0, k) => G0.forget[k].half, Object.keys(g0.forget), 0);
  });
  document.getElementById('findings').innerHTML = h;
}
function balance() {
  const F = window.ENERGY_TEXT || {}, B = E.balance || {}; let h = '';
  for (const [name, tab] of Object.entries(B)) {
    const fly = tab[0] && tab[0].fruit !== undefined, arms = ['shelf', 'flat', 'sleep', 'heat'].filter(a => tab.some(r => r.arm === a)), ms = [...new Set(tab.map(r => r.m))].sort((a, b) => a - b), seeds = [...new Set(tab.map(r => r.seed))];
    h += `<h3>${fly ? 'Fruit fly: fruit per 20 s' : 'Biped'}</h3><div class="scroll"><table><tr><th>density</th><th>seed</th>${arms.map(a => `<th class="n" colspan="${fly ? 1 : 3}">${a}</th>`).join('')}</tr>`;
    if (!fly) h += `<tr><td></td><td></td>${arms.map(() => th('up') + th('speed at .4') + th('mark miss m')).join('')}</tr>`;
    ms.forEach(m => seeds.forEach(s => {
      h += `<tr><td>${m === 0.5 ? '½' : m}×</td><td>${s}</td>` + arms.map(a => { const r = tab.find(x => x.arm === a && x.m === m && x.seed === s); if (!r) return fly ? '<td></td>' : '<td></td><td></td><td></td>';
        return fly ? `<td class="n">${fmt(r.fruit, 1)}${r.crashes ? ` <span class="note">(${r.crashes} crashes)</span>` : ''}</td>` : td(r.up, 2) + td(r.speed04, 2) + td(r.mark, 2); }).join('') + '</tr>';
    }));
    h += '</table></div>';
  }
  document.getElementById('balance').innerHTML = (F.balanceIntro || '') + h;
  document.getElementById('honest').innerHTML = F.honest || '';
  document.getElementById('meaning').innerHTML = F.meaning || '';
}
findings(); balance();
})();
