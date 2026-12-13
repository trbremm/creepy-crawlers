// The pillbug's want layer as the designer wrote it (autobrain/gaits.py, log 2026-12-13 16:28).
// Each function is one want line of autobrain/out/pillbug.sheet.json, run as its exact rule
// (oracle first, L80). The numbers come from DESIGN, which the designer computed from the body
// card's cost table. The reflex layer (shell, drive, leg cells) is the frozen board's, unchanged.
import { DESIGN } from './designed-numbers.mjs';

const clamp = (x, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, x));

// Each entry: the sheet line it runs, what it reads and writes.
export function designedHead(design = DESIGN, cells = null) {
  const { steer_max: top, gait } = design;
  const rough = gait.rates.roll_by_cause['rough ground'] - gait.rates.roll_smooth;
  const lines = {
    // turn (G1c): the scent arrow is the bearing; steer is its angle.
    turn: gradient => clamp(Math.atan2(gradient[1], gradient[0]) * design.turn.gain, -top, top),
    // keep_off (G7): turn away from the pressed side. Whiskers: front-left, front-right, side-left, side-right.
    keep_off: w => cells?.keep_off ? cells.keep_off(...w)[0]
      : design.keep_off.gain * ((w[1] + w[3]) / 2 - (w[0] + w[2]) / 2),
    // steer_sum: avoiding outvotes heading home.
    steer_sum: (s, off) => clamp(s + off, -top, top),
    // gait (G8, G11): does rolling pay from here? Distance left from the scent, ground from the
    // feeler tips (lead) and the contact under the body.
    gait(scent, tips, contact, committed) {
      if (cells?.gait) return cells.gait(scent, Math.max(tips[0], tips[1]), contact, committed)[0];
      const left = -Math.log(Math.max(scent, 1e-6));
      const ground = Math.max(tips[0], tips[1], contact);
      const saving = (gait.rates.walk - gait.rates.roll_smooth - rough * ground) * left;
      // Open, the curl must be earned back. Curled, it is already paid: stay while rolling is cheaper.
      const margin = committed > 0.5 ? saving : saving - gait.switch_cost;
      return clamp(0.5 + margin / gait.switch_cost);
    },
    // commit (G9): a latch between the want and the shell.
    commit: (want, committed) => want > gait.hold.up ? 1 : want < gait.hold.down ? 0 : committed,
    // arrive (G10): stop and open under cover.
    arrive: cover => 1 - cover,
  };
  let committed = 0;
  function step(sensed) {
    const go = lines.arrive(sensed.cover);
    const want = lines.gait(sensed.scent, sensed.tips, sensed.contact, committed);
    committed = go > 0.5 ? lines.commit(want, committed) : 0;
    const steer = lines.steer_sum(lines.turn(sensed.gradient), lines.keep_off(sensed.whiskers));
    return { seek: go, roll: committed, rollWant: want, steer: Math.PI * steer };
  }
  return { step, lines, reset() { committed = 0; } };
}
