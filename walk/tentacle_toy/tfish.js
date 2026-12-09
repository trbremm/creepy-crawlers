// Prey fish for the tentacle feeding game (2026-12-09, owner: "Oh the tentacles can eat fish in that game!").
// The aquarium's fish (water/: shelf clock -> wave_body_avg_s2 chain -> fin_es cell per joint; eye ring -> bearing -> steer -> relay cord),
// shrunk into the tentacle's side view: 1 fish metre = SCL tentacle metres (the 2.5 m pond fish becomes 15 cm and swims about 0.4 m/s,
// near the stream's 0.3 m/s). Its eye ring looks at a lure on the far side of the tank (the hand-written "swim across" goal).
// Fear (no new training): the terrain page's danger eye, a second copy of the fish's own bearing ring that looks at the arm's joints and
// at the floor and roof under and over it, through a half-turn seam and the shelf arrow adder (libbug.js DangerSeer).
// Needs WATER (water.js, loaded with its parts), LIBBUG (libbug.js) and ADDERS (docs/terrain/adders.js) first.
(function (root) {
const WA = root.WATER, LB = root.LIBBUG;
const TF = { TAU: 0.5, SCL: 0.06, SEE: 0.6, GAIN: 1.5, FLOOR: 0.4, ROOF: 2.26, LURE: 0.48, N: 8, R0: 0.022 / 0.06 };   // SEE, LURE in tentacle metres; R0: capsule radius per unit scale
// Shapes (owner, 2026-12-09: "Can the fishes have different sizes and lengths?"): n joints (body length 0.5 + 0.25 n fish metres) and scale
// (tentacle metres per fish metre). The shelf wave and cord chains run on any number of joints, so nothing is retrained; one pool slot = one shape.
TF.SHAPES = [{ n: 8, scl: 0.06 }, { n: 5, scl: 0.08 }, { n: 12, scl: 0.04 }, { n: 6, scl: 0.05 }, { n: 10, scl: 0.05 }, { n: 8, scl: 0.075 }];
const shapeOf = sh => { const n = (sh && sh.n) || TF.N, scl = (sh && sh.scl) || TF.SCL, len = (0.5 + 0.25 * n) * scl, r = TF.R0 * scl; return { n, scl, len, r, cx: -0.125 * n, mass: 0.1 * (len / 0.15) * (scl / 0.06) }; };
TF.LEN = shapeOf().len; TF.R = shapeOf().r; TF.shapeOf = shapeOf;
function spec(i) { const fins = WA.parts.fins.filter(f => f.startsWith('fin_es')); return { clock: ['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave: 'wave_body_avg_s2', cord: 'relay_avg_s3', bearing: `bearing_s${i}`, steer: `steer_s${i}`, muscle: fins[(i - 1) % fins.length] || 'hand' }; }
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
class Prey {
  // The pond fish swims in its own plane, its body wave sideways (owner, 2026-12-09: "the fish are using up and down movement instead of
  // lateral"). In the tentacle's side view that plane is horizontal: the wave beats in depth, out of the picture. From the swim we keep only
  // what a fish's sideways wave gives it: the advance along its mean heading, and the turn of that mean heading (a low-pass of its head's angle,
  // TAU seconds). The turn steers the fish up or down in the picture (its fins' job in a real fish); the sideways sway stays in depth.
  // x, z: start (tentacle metres), dir: +1 swims right, -1 left; goalZ: the lure's height; mix: 1-3 (eye/steer/fin seed); fear: danger eye on
  constructor(x, z, dir, goalZ, mix = 1, fear = true, gain = TF.GAIN, adder = 1, shape = null) {
    const sh = this.sh = shapeOf(shape); this.scl = sh.scl; this.cx = sh.cx;
    this.body = WA.fish(sh.n); this.brain = new WA.FishBrain(spec(mix), sh.n); this.fear = fear; this.dir = dir; this.goalZ = goalZ; this.mix = mix;
    if (fear) this.brain.seer = this.danger = new LB.DangerSeer(this.brain.seer, adder, gain);
    const th = dir > 0 ? 0 : Math.PI; this.body.reset(0, 0, th); this.mth = th; this.W = { x, z, ph: th }; this.v = [0, 0]; this.fearN = 0;
  }
  centre() { return [this.W.x, this.W.z]; }
  get th() { return this.W.ph; }
  sync(cx, cz, th) { this.W = { x: cx, z: cz, ph: th }; }   // pose from the physics (when touched)
  nose() { const W = this.W, h = this.sh.len / 2; return [(W.x + h * Math.cos(W.ph)) / this.scl, (W.z + h * Math.sin(W.ph)) / this.scl]; }   // fish metres
  step(arm) {    // arm: the tentacle's joints [[x, z], ...] in tentacle metres. Returns the fish's middle, heading and velocity after one tick.
    const b = this.body, S = this.scl, W = this.W, nose = this.nose(), ph = W.ph;
    const goal = [this.dir * 3 / S, this.goalZ / S], gx = goal[0] - nose[0], gy = goal[1] - nose[1], gl = Math.hypot(gx, gy) || 1;
    const lure = [nose[0] + TF.LURE / S * gx / gl, nose[1] + TF.LURE / S * gy / gl], eye = WA.ringEyes(nose, ph, [lure]);
    if (this.fear) { const pts = arm.map(p => [p[0] / S, p[1] / S]); pts.push([nose[0], TF.FLOOR / S], [nose[0], TF.ROOF / S]);
      this.danger.danger = LB.dangerEyes(nose, ph, pts, 12, TF.SEE / S); if (this.danger.danger.some(v => v > 0.3)) this.fearN++; }
    const x0 = b.x, y0 = b.y, th0 = b.th; b.step(this.brain.step(eye));
    const m0 = this.mth, thU = th0 + wrap(b.th - th0); this.mth += (thU - this.mth) * Math.min(1, WA.WC.DT / TF.TAU);
    const U = (b.x - x0) * Math.cos(m0) + (b.y - y0) * Math.sin(m0), x1 = W.x, z1 = W.z;
    W.ph = ph + (this.mth - m0); const pm = (ph + W.ph) / 2; W.x += U * S * Math.cos(pm); W.z += U * S * Math.sin(pm);
    this.v = [(W.x - x1) / WA.WC.DT, (W.z - z1) / WA.WC.DT];
    return { x: W.x, z: W.z, th: W.ph, v: this.v };
  }
  shape3() {    // the body for drawing: [along, depth] in tentacle metres from the middle, along the mean heading (nose first, then the joints)
    const b = this.body, pts = [b.noseWorld(), ...b.points()[0]], c = Math.cos(this.mth), s = Math.sin(this.mth);
    let mx = 0, my = 0; for (const p of pts) { mx += p[0] / pts.length; my += p[1] / pts.length; }
    return pts.map(p => [((p[0] - mx) * c + (p[1] - my) * s) * this.scl, (-(p[0] - mx) * s + (p[1] - my) * c) * this.scl]);
  }
}
root.TFISH = { TF, Prey, spec, wrap };
if (typeof module !== 'undefined') module.exports = root.TFISH;
})(typeof window !== 'undefined' ? window : globalThis);
