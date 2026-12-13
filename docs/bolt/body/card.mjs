/** The motion half of the body card in the browser: the same fit as sphero/bodycard.py
 *  (`python -B -m unittest sphero.check_bodycard` holds the two together). */
const median = a => { const s = a.filter(v => v != null).sort((x, y) => x - y); return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null; };
const UPS = Array.from({ length: 30 }, (_, i) => Math.exp(Math.log(0.03) + i * (Math.log(0.9) - Math.log(0.03)) / 29));

/** Unit first-order answer to a push from `on` to `off`, seen `delay` late. */
export function response(t, on, off, delay, up, down) {
  const a = on + delay, b = off + delay;
  if (t < a) return 0;
  if (t < b) return 1 - Math.exp(-(t - a) / up);
  return (1 - Math.exp(-(b - a) / up)) * Math.exp(-(t - b) / down);
}

function fitPush(t, speed, on, off) {
  let best = null;
  for (let d = 0; d < 50; d++) for (const up of UPS) for (const down of UPS) {
    const delay = d * 0.01;
    let mm = 0, ms = 0;
    const m = t.map(x => response(x, on, off, delay, up, down));
    for (let i = 0; i < m.length; i++) { mm += m[i] * m[i]; ms += m[i] * speed[i]; }
    mm = Math.max(mm, 1e-12);
    const v = ms / mm;
    let err = 0;
    for (let i = 0; i < m.length; i++) err += (speed[i] - v * m[i]) ** 2;
    if (!best || err < best.err) best = { err, loop_delay_s: delay, lag_s: up, stop_lag_s: down, top_mps: v };
  }
  const mean = speed.reduce((a, b) => a + b, 0) / speed.length;
  best.r2 = 1 - best.err / (speed.reduce((a, b) => a + (b - mean) ** 2, 0) || 1);
  return best;
}

/** One `pulse` recording (an array of hardware.py records). */
export function readPush(lines) {
  const samples = lines.filter(l => l.event === 'sample'), sent = lines.filter(l => l.event === 'command' && l.sent);
  const on = sent.find(c => c.motor), off = on && sent.find(c => !c.motor && c.send_t > on.send_t);
  if (!on || samples.length < 8) return null;
  const t0 = samples[0].host_t, t = samples.map(s => s.host_t - t0);
  const pos = samples.map(s => s.sample.position), vel = samples.map(s => s.sample.velocity);
  const travel = [pos.at(-1)[0] - pos[0][0], pos.at(-1)[1] - pos[0][1]], dist = Math.hypot(...travel);
  const out = { units: on.motor, odometry_cm: 100 * dist, moved: dist >= 0.015, t, on: on.send_t - t0, off: off ? off.send_t - t0 : t.at(-1) };
  if (!out.moved) return out;
  out.speed = vel.map(v => (v[0] * travel[0] + v[1] * travel[1]) / dist);
  return Object.assign(out, fitPush(t, out.speed, out.on, out.off));
}

/** pushes = readPush results; tapeCm = one tape reading per push, or null. */
export function buildCard(pushes, tapeCm = null) {
  const moving = pushes.filter(p => p && p.moved), stuck = pushes.filter(p => p && !p.moved);
  if (!moving.length) return null;
  const good = moving.filter(p => p.r2 >= 0.8), use = good.length ? good : moving;
  const top = Math.max(...use.map(p => p.units)), strongest = use.filter(p => p.units === top);
  const shape = Object.fromEntries(['loop_delay_s', 'lag_s', 'stop_lag_s'].map(k => [k, median(strongest.map(p => p[k]))]));
  for (const p of moving) {
    let mm = 0, ms = 0;
    p.t.forEach((x, i) => { const m = response(x, p.on, p.off, shape.loop_delay_s, shape.lag_s, shape.stop_lag_s); mm += m * m; ms += m * p.speed[i]; });
    p.top_mps = ms / mm;
  }
  const levels = [...new Set(use.map(p => p.units))];
  const u = use.map(p => p.units), v = use.map(p => p.top_mps);
  let slope, offset = 0;
  if (levels.length >= 3) {
    const n = u.length, mv = v.reduce((a, b) => a + b, 0) / n, mu = u.reduce((a, b) => a + b, 0) / n;
    slope = v.reduce((a, x, i) => a + (x - mv) * (u[i] - mu), 0) / v.reduce((a, x) => a + (x - mv) ** 2, 0);
    offset = mu - slope * mv;
  } else slope = u.reduce((a, x, i) => a + x * v[i], 0) / v.reduce((a, x) => a + x * x, 0);
  let ruler = null;
  if (tapeCm) ruler = median(pushes.map((p, i) => p && p.moved && tapeCm[i] > 2 ? p.odometry_cm / tapeCm[i] : null));
  return { units_per_mps: slope, units_offset: offset, floor_units: Math.min(...moving.map(p => p.units)),
    floor_bracket: [Math.max(0, ...stuck.map(p => p.units)), Math.min(...moving.map(p => p.units))], ...shape, period_s: 0.1, ruler };
}
