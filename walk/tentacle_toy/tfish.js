// Prey fish for the tentacle feeding game (2026-12-09, owner: "Oh the tentacles can eat fish in that game!").
// The aquarium's fish (water/: shelf clock -> wave_body_avg_s2 chain -> fin_es cell per joint; eye ring -> bearing -> steer -> relay cord),
// shrunk into the tentacle's side view: 1 fish metre = SCL tentacle metres (the 2.5 m pond fish becomes 15 cm and swims about 0.4 m/s,
// near the stream's 0.3 m/s). Its eye ring looks at a lure on the far side of the tank (the hand-written "swim across" goal).
// Fear (no new training): the terrain page's danger eye, a second copy of the fish's own bearing ring that looks at the arm's joints and
// at the floor and roof under and over it, through a half-turn seam and the shelf arrow adder (libbug.js DangerSeer).
// Needs WATER (water.js, loaded with its parts), LIBBUG (libbug.js) and ADDERS (docs/terrain/adders.js) first.
(function (root) {
const WA = root.WATER, LB = root.LIBBUG;
const TF = { SCL: 0.06, SEE_D: 10, GAIN: 1.5, FLOOR: 0.4, ROOF: 2.26, LURE: 8, CX: -1.0 };   // CX: the fish's middle, in fish metres behind its body origin
TF.LEN = 2.5 * TF.SCL; TF.R = 0.022;
function spec(i) { const fins = WA.parts.fins.filter(f => f.startsWith('fin_es')); return { clock: ['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave: 'wave_body_avg_s2', cord: 'relay_avg_s3', bearing: `bearing_s${i}`, steer: `steer_s${i}`, muscle: fins[(i - 1) % fins.length] || 'hand' }; }
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
class Prey {
  // x, z: start (tentacle metres), dir: +1 swims right, -1 left; goalZ: the lure's height; mix: 1-3 (eye/steer/fin seed); fear: danger eye on
  constructor(x, z, dir, goalZ, mix = 1, fear = true, gain = TF.GAIN, adder = 1) {
    this.body = WA.fish(); this.brain = new WA.FishBrain(spec(mix)); this.fear = fear; this.dir = dir; this.goalZ = goalZ; this.mix = mix;
    if (fear) this.brain.seer = this.danger = new LB.DangerSeer(this.brain.seer, adder, gain);
    const th = dir > 0 ? 0 : Math.PI; this.body.reset(x / TF.SCL - TF.CX * Math.cos(th), z / TF.SCL - TF.CX * Math.sin(th), th);
    this.v = [0, 0]; this.fearN = 0;
  }
  centre() { const b = this.body, c = Math.cos(b.th), s = Math.sin(b.th); return [(b.x + c * TF.CX) * TF.SCL, (b.y + s * TF.CX) * TF.SCL]; }
  sync(cx, cz, th) { const b = this.body; b.th = th; b.x = cx / TF.SCL - TF.CX * Math.cos(th); b.y = cz / TF.SCL - TF.CX * Math.sin(th); }   // pose from the physics (when touched)
  step(arm) {    // arm: the tentacle's joints [[x, z], ...] in tentacle metres. Returns the fish's middle and heading after one tick.
    const b = this.body, nose = b.noseWorld(), c0 = this.centre();
    const goal = [this.dir * 3 / TF.SCL, this.goalZ / TF.SCL], gx = goal[0] - nose[0], gy = goal[1] - nose[1], gl = Math.hypot(gx, gy) || 1;
    const lure = [nose[0] + TF.LURE * gx / gl, nose[1] + TF.LURE * gy / gl], eye = WA.ringEyes(nose, b.th, [lure]);
    if (this.fear) { const pts = arm.map(p => [p[0] / TF.SCL, p[1] / TF.SCL]); pts.push([nose[0], TF.FLOOR / TF.SCL], [nose[0], TF.ROOF / TF.SCL]);
      this.danger.danger = LB.dangerEyes(nose, b.th, pts, 12, TF.SEE_D); if (this.danger.danger.some(v => v > 0.3)) this.fearN++; }
    b.step(this.brain.step(eye)); const c1 = this.centre(); this.v = [(c1[0] - c0[0]) / WA.WC.DT, (c1[1] - c0[1]) / WA.WC.DT];
    return { x: c1[0], z: c1[1], th: b.th, v: this.v };
  }
  points() { return this.body.points()[0].map(p => [p[0] * TF.SCL, p[1] * TF.SCL]); }   // the body chain (head end first) for drawing
  head() { const b = this.body, c = Math.cos(b.th), s = Math.sin(b.th); return [(b.x + c * 0.1) * TF.SCL, (b.y + s * 0.1) * TF.SCL]; }
}
root.TFISH = { TF, Prey, spec, wrap };
if (typeof module !== 'undefined') module.exports = root.TFISH;
})(typeof window !== 'undefined' ? window : globalThis);
