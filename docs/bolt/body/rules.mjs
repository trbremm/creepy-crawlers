/** Roll to a mark straight ahead and stop on it: two hand rules at the roll port.
 *  Scaffolds for bring-up, not learned parts. Both read only what a body card holds
 *  (sphero/bodycard.py, docs/bolt/body/card.mjs), so the same rule runs on the twin's
 *  guess, on a fitted card, in the toy and, through sphero/roll-to-mark.mjs, on the real ball. */
export const HOST_GAIN = 200;
export const CRUISE = 0.2;   // m/s the coast rule asks for, by the card's own speed scale
export const TWIN_GUESS = Object.freeze({ units_per_mps: 200, units_offset: 0, floor_units: 0,
  loop_delay_s: 0.14, stop_lag_s: 0.2, period_s: 0.1, ruler: 1 });

export function makeController({ rule = 'coast', card = TWIN_GUESS, mark = 0.4 } = {}) {
  const c = { ...TWIN_GUESS, ...card }, goal = mark * (c.ruler ?? 1);   // the mark in the ball's own ruler
  const units = speed => c.units_offset + c.units_per_mps * speed;
  let done = false;
  return sample => {
    const x = sample.position[0], v = Math.max(0, sample.velocity[0]);
    let u = 0;
    if (rule === 'coast') {
      // Cruise, then cut the motor once what is left equals what it will still roll.
      if (goal - x <= v * (c.loop_delay_s + c.stop_lag_s + c.period_s / 2)) done = true;
      if (!done) u = Math.min(30, Math.max(units(CRUISE), c.floor_units + 2));
    } else {
      // Speed in proportion to what is left, seen through the loop delay.
      const left = goal - x - v * c.loop_delay_s;
      if (left > 0.005) u = Math.min(30, Math.max(c.floor_units, units(left / 0.6)));
    }
    return { speed: u / HOST_GAIN, heading: 0 };
  };
}
