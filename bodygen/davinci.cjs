// Compare the Pyro centreline with an independent projection of the original solver.
const assert = require('node:assert/strict');
const { WA, BG } = require('./lab.cjs');
require('../docs/bodygen/cards.js');
require('../docs/bodygen/draw.js');
require('../docs/bodygen/davinci.js');
const { DaVinci: D, DaVinciCards: cards } = globalThis;
const original = JSON.stringify(cards);
globalThis.Pyro = { tint() {} };
const scale = 23, project = ([x, y]) => [120 + x * scale, 80 - y * scale];
let drawn, worst = 0;
const kit = { curve() {}, knot() {}, ball() {}, tube(points) { drawn = points; } };
for (const segments of [8, 12]) for (const axis of ['plain', 'mirrored']) {
  for (const length of [0.25, 0.35]) {
    const plan = D.build(D.fish(cards.fish, { segments, spine: { axis, piece_length: length } }));
    const live = BG.waterBody(plan, WA), reference = WA.fish(segments, length);
    for (const body of [live, reference]) body.reset(2, -1, 0.7);
    for (let t = 0; t < 100; t++) {
      const bends = Array.from({ length: segments }, (_, i) => 0.45 * Math.sin(i - t / 9));
      live.step([bends]);
      reference.step([bends.map(v => axis === 'plain' ? v : -v)]);
      assert.deepEqual(live.points(), reference.points());
      D.drawFish(kit, live, project, { scale, eyes: true });
      assert.equal(drawn.length, segments + 1);
      reference.points()[0].map(project).forEach(([x, y], i) => {
        worst = Math.max(worst, Math.hypot(x - drawn[i][0], y - drawn[i][1]));
      });
    }
  }
}
assert.ok(worst < 1e-9);
assert.throws(() => D.build(D.fish(cards.fish, { segments: 0 })), /segment count/);
assert.throws(() => D.build(D.fish(cards.fish, { spine: { piece_length: -1 } })), /dimensions/);
const bad = structuredClone(cards.fish);
bad.card.actions.bends.size--;
assert.throws(() => D.build(bad), /driven joints/);
const bug = D.build(cards.pillbug), marks = [];
D.shell({ curve(points) { marks.push(points[2][0] - 3); } }, bug, 34, 13);
assert.equal(marks.length, 7);
marks.forEach((x, i) => {
  assert.ok(Math.abs(x - (3 - i) * 34 * 0.23) < 1e-10);
  assert.equal(bug.limbs[2 * i].hip[0], bug.pieces[i].at[0]);
});
assert.equal(JSON.stringify(cards), original);
console.log('800 fish frames, maximum projection error in pixels', worst, 'and 7 shell marks OK');

// Capture only the faceted surface. The two sides of each section straddle
// the measured point, even when the spine turns and the radius changes.
require('../docs/bodygen/facets.js');
const polygons = [];
let vertices;
const context = {
  beginPath() { vertices = []; }, closePath() {},
  moveTo(x,y) { vertices.push([x,y]); }, lineTo(x,y) { vertices.push([x,y]); },
  fill() { polygons.push(vertices); },
};
const points = [[0, 0], [10, 0], [14, -8], [12, -16]];
const radii = [3, 2.5, 2, 1];
D.facets({ctx: context}).tube(points, radii);
const edge = polygons[0];
assert.equal(edge.length, 2 * points.length);
points.forEach(([x,y],i) => {
  const a = edge[i], b = edge.at(-1-i);
  assert.ok(Math.hypot((a[0]+b[0])/2-x, (a[1]+b[1])/2-y) < 1e-10);
  assert.ok(Math.abs(Math.hypot(a[0]-x,a[1]-y)-radii[i]) < 1e-10);
});
const native = { arc() {}, ellipse() {}, lineTo() {} };
const oldArc = native.arc, oldEllipse = native.ellipse;
const view = { mode: 'facets', draws: 0 };
const restore = D.discs(native, view);
native.arc(0,0,10,0,Math.PI);
assert.equal(view.draws,0);
native.arc(0,0,10,0,2*Math.PI);
assert.equal(view.draws,1);
restore();
assert.equal(native.arc,oldArc);
assert.equal(native.ellipse,oldEllipse);
console.log('Facets preserve joint centres and radii. Partial arcs pass through and the adapter detaches.');
