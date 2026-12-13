// The pillbug grown from its genome (pillbug/genome.json, log 2026-12-13 17:00).
// Born with the designer's want lines and the TYPED cost table as a belief. While it lives it
//   - walks to a clock grown from a beat gene (a pulse ring with a sign seam, volumes/genome.py),
//   - learns what each gait costs on each ground from the drop of its own reserve,
//   - grows a memory strip for stones when it touches one again too soon.
// The shell, drive and leg reflexes are the frozen board's, as in the designed pillbug.
import { GENOME } from './grown-genome.mjs';

const clamp = (x, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, x));

// The grown clock: run the descriptor's ring as written (unit delays; 'half' negates, 'add' passes).
export function grownClock(beat = GENOME.beat) {
  const names = Object.keys(beat.ring).filter(name => /^c\d+$/.test(name));
  // Each cell's one delayed link (the tip's 'select' passes it while the ring stays closed).
  const link = name => beat.ring[name].inputs.find(input => input?.from);
  let cells = names.map(name => link(name).initial);                       // the delayed input each cell is about to read
  const n = names.length;
  function tick() {
    const out = names.map((name, i) => (beat.ring[name].op === 'half' ? -cells[i] : cells[i]));
    cells = names.map(name => out[names.indexOf(link(name).from.split('.')[0])]);
    return out;
  }
  let out = tick();
  // Cells sit on a half circle; the negated spark reads as the other half. The dipole is the phase arrow.
  const arrow = () => out.reduce(([x, y], value, i) => [x + value * Math.cos(Math.PI * i / n), y + value * Math.sin(Math.PI * i / n)], [0, 0]);
  return { step() { out = tick(); }, arrow, flash: () => out[0] > 0, cells: () => [...out] };
}

// memory: what an earlier life left (cost rates, strip length). options switch parts off for controls.
export function grownHead({ genome = GENOME, memory = null, learn = true, grow = true, inertia = 'split', slope = true, clean = true, stoneRead = 'mean' } = {}) {
  const design = genome.wants.design, { steer_max: top, gait } = design;
  // Belief per gait, ground [smooth, rough] and slope [down, level, up]. The genome knows nothing of slopes:
  // all three start at the same number. slope: false keeps one bucket (the run that taught "rolling is dear").
  const SLOPES = slope ? 3 : 1;
  const spread = r => Array.from({ length: SLOPES }, () => r);
  const prior = { walk: [spread(gait.rates.walk), spread(gait.rates.walk)],
    roll: [spread(gait.rates.roll_smooth), spread(gait.rates.roll_by_cause['rough ground'])] };
  const slopeOf = tilt => !slope ? 0 : tilt > genome.cost_memory.slope ? 2 : tilt < -genome.cost_memory.slope ? 0 : 1;
  const D0 = genome.cost_memory.confidence_m, horizon = genome.cost_memory.horizon_m;
  const fresh = () => Object.fromEntries(['walk', 'roll'].map(g => [g, prior[g].map(row => row.map(r => ({ E: r * D0, D: D0 })))]));
  let cost = memory?.cost ? structuredClone(memory.cost) : fresh();
  let cells = memory?.cells ?? genome.stone_memory.cells;
  const rate = (g, c, k) => cost[g][c][k].E / cost[g][c][k].D;
  const LEVEL = slope ? 1 : 0;
  const clock = grownClock(genome.beat);
  let switchCost = memory?.switchCost ?? gait.switch_cost, entries = memory?.entries ?? 0, entering = false, entry = 0;
  let strip = [], committed = 0, lastEnergy = null, lastSpeed = 0, touching = false, sinceTouch = Infinity, lessons = 0, grew = 0;

  function feel(sensed, body) {
    // Tiredness as a sense: the reserve's drop is the felt cost of what the body is doing.
    const spent = lastEnergy === null ? 0 : lastEnergy - body.energy;
    lastEnergy = body.energy;
    // Second order (PR 329's load, turned on the bug's own bill): the motion energy the shell gains or loses.
    const v2 = body.speed * body.speed, before = lastSpeed, change = Math.abs(body.speed - lastSpeed);
    const invested = body.rolling ? genome.cost_memory.motion_per_v2 * (v2 - lastSpeed * lastSpeed) : 0;
    lastSpeed = body.speed;
    if (!learn || sensed.cover || spent < 0) { entering = false; return; }
    // inertia: how the felt cost is booked (the first three are the failed runs, kept as controls).
    //   'none'   every drop is a cost per metre (taught that rolling is dear: getting started is paid up front);
    //   'steady' only steady speed teaches (never learned gravel: there the shell is always slowing);
    //   'second' the drop minus the motion energy gained (still booked the start-up heat per metre);
    //   'split'  while the shell is closing or its speed is still rising, the bug is ENTERING the gait:
    //            that spend is a one-off, learned as the cost of switching. Otherwise it is a running cost:
    //            the drop minus motion gained, plus motion lost (slowing on gravel counts double).
    const closing = committed > 0.5 && !body.rolling;
    const gaining = body.rolling && (body.speed === 0 || body.speed - before > genome.cost_memory.settled * body.speed);
    if (inertia === 'split') {
      if (closing || (entering && gaining)) { entering = true; entry += spent; return; }
      if (entering) {
        entries++;
        switchCost += (entry - switchCost) / (entries + 1);          // the genome's belief counts as one entry
        entering = false; entry = 0; lessons++;
      }
    }
    const running = body.rolling ? body.curl === 1 : body.curl === 0;
    if (!running || (spent === 0 && body.moved === 0)) return;
    // Causes the bug can sense and that are not the ground's doing are kept out of the rate (fifth run:
    // braking before gravel and bumping stones both taught "rolling on smooth ground is dear").
    if (clean && body.rolling && (committed < 0.5 || Math.max(...sensed.whiskers) > 0.08)) return;
    if (inertia === 'steady' && change > 0.02 * Math.max(body.speed, 1e-6)) return;
    const felt = inertia === 'none' || inertia === 'steady' ? spent : Math.max(0, spent - invested);
    const g = body.rolling ? 'roll' : 'walk', c = sensed.contact > 0.5 ? 1 : 0, k = slopeOf(body.tilt);
    const was = rate(g, c, k);
    cost[g][c][k].E += felt;
    cost[g][c][k].D += body.moved;
    if (Math.abs(rate(g, c, k) - was) > 0.1 * was) lessons++;
    // Forgetting: with distance travelled every learned rate fades back to the genome's belief.
    const keep = Math.exp(-body.moved / horizon);
    for (const gaitName of ['walk', 'roll']) cost[gaitName].forEach((row, i) => row.forEach((a, j) => {
      const r0 = prior[gaitName][i][j];
      a.E = r0 * D0 + (a.E - r0 * D0) * keep;
      a.D = D0 + (a.D - D0) * keep;
    }));
  }
  function wantRoll(sensed, body) {
    const k = slopeOf(body.tilt);
    // The designer's G8 arithmetic on the learned rates.
    const left = -Math.log(Math.max(sensed.scent, 1e-6));
    const ground = Math.max(sensed.tips[0], sensed.tips[1], sensed.contact);
    const at = g => rate(g, 0, k) + (rate(g, 1, k) - rate(g, 0, k)) * ground;
    const saving = (at('walk') - at('roll')) * left;
    // A switch is paid to enter; leaving is only worth it if coming back would not be (clean: the same cost).
    const margin = committed > 0.5 ? saving + (clean ? switchCost : 0) : saving - switchCost;
    return clamp(0.5 + margin / switchCost);
  }
  function keepOff(w) {
    const now = (w[1] + w[3]) / 2 - (w[0] + w[2]) / 2;
    const pressed = Math.max(...w) > 0.08;
    if (pressed && !touching) {
      // Touched again soon after the last touch, with nothing left in memory: the strip was too short.
      const empty = strip.every(x => x === 0);
      if (grow && empty && sinceTouch < genome.stone_memory.retouch_ticks && cells < genome.stone_memory.budget) {
        cells = Math.min(genome.stone_memory.budget, cells + genome.stone_memory.grow_by);
        grew++;
      }
    }
    sinceTouch = pressed ? 0 : sinceTouch + 1;
    touching = pressed;
    // Read the strip as a mean, not a sum (finding 11; the summed strip of the sixth run held the turn at
    // full strength for the whole memory and turned the bug round into the stone).
    const total = strip.reduce((sum, x) => sum + x, 0);
    const remembered = stoneRead === 'sum' ? total : strip.length ? total / strip.length : 0;
    strip.unshift(now);                      // age is distance along the strip
    strip.length = Math.min(strip.length, cells);
    return design.keep_off.gain * clamp(now + remembered, -1, 1);
  }
  function step(sensed, body) {
    clock.step();
    feel(sensed, body);
    const go = body.need * (1 - sensed.cover);                               // arousal: the need itself
    const want = wantRoll(sensed, body);
    committed = sensed.cover ? 0 : want > gait.hold.up ? 1 : want < gait.hold.down ? 0 : committed;
    const turn = clamp(Math.atan2(sensed.gradient[1], sensed.gradient[0]) * design.turn.gain, -top, top);
    const steer = clamp(turn + keepOff(sensed.whiskers), -top, top);
    return { seek: go, roll: committed, rollWant: want, steer: Math.PI * steer };
  }
  return {
    step, phase: () => { const [x, y] = clock.arrow(); return Math.atan2(y, x); },
    reset() { committed = 0; strip = []; lastEnergy = null; lastSpeed = 0; entering = false; entry = 0; touching = false; sinceTouch = Infinity; },
    memory: () => ({ cost: structuredClone(cost), cells, switchCost, entries }),
    report: () => ({ cells, grew, lessons, switchCost, rates: { walk: [rate('walk', 0, LEVEL), rate('walk', 1, LEVEL)], roll: [rate('roll', 0, LEVEL), rate('roll', 1, LEVEL)],
      up: slope ? { walk: rate('walk', 0, 2), roll: rate('roll', 0, 2) } : null } }),
  };
}
