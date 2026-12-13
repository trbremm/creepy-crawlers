/** Recordings of a first day with a hidden fake ball, in hardware.py's file format.
 *
 *   node sphero/fake_day.mjs quiet|taps|observe|push|roll --seed 7 --out FILE [--units 20 --bearing 0]
 *                                                    [--card card.json --mark 0.3 --rule coast]
 *
 * Prints what a tape measure would read (cm). Used by `python sphero/day_one.py --demo`
 * and by sphero/bodycard_loop.mjs. No Bluetooth, no robot.
 */
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { FakeBall, drawBody, jsonl, random } from './fake_ball.mjs';
import { makeController } from './roll-to-mark.mjs';

/** The pushes of day one: [motor units, bearing in degrees (positive left)]. */
export const LADDER = [[8, 0], [12, 0], [16, 0], [20, 0], [30, 0], [30, 90]];
export const PUSH_SECONDS = 0.8;

/** What a perfect card would say about a body, in the ball's own ruler. */
export function truth(b) {
  const loss = 1 + b.tau * b.drag;
  return { units_per_mps: b.unitsPerMps * loss / b.ruler, units_offset: 0, floor_units: Math.ceil(b.floor),
    loop_delay_s: b.commandDelay + b.sensorDelay, lag_s: b.tau / loss, stop_lag_s: b.tau / loss,
    period_s: b.period, ruler: b.ruler, self_gain: b.selfGain * b.noseSign / b.ruler, nose_axis: b.noseAxis, noise_g: b.noise };
}

export function knocksFor(seed) {
  const R = random(seed + 5), knock = R.log(0.03, 0.2);   // ASSUMED size of a firm knock at the sensor, g
  return { knock, knocks: [3, 4.5, 6, 7.5, 9].map(t => ({ t, g: knock * R.uniform(0.7, 1.4) })) };
}

/** All recordings of one day into dir. Returns push files, tape readings (cm) and the knock size. */
export function record(body, seed, dir) {
  mkdirSync(dir, { recursive: true });
  const ball = new FakeBall(body, seed), R = random(seed + 6), files = [], tape = [];
  LADDER.forEach(([units, bearing], i) => {
    const { lines, truth: end } = ball.pulse({ units, bearing, pulseSeconds: PUSH_SECONDS, seconds: 3 });
    const file = join(dir, `push-${i + 1}-${units}u-${bearing}deg.jsonl`);
    writeFileSync(file, jsonl(lines));
    files.push(file);
    tape.push(Math.max(0, 100 * Math.hypot(...end.position) + R.normal(0, 0.3)));
  });
  const { knock, knocks } = knocksFor(seed);
  writeFileSync(join(dir, 'quiet.jsonl'), jsonl(ball.listen({ seconds: 8 })));
  writeFileSync(join(dir, 'taps.jsonl'), jsonl(ball.listen({ seconds: 11, knocks })));
  return { files, tape, knock };
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const { values, positionals: [kind] } = parseArgs({ allowPositionals: true, options: {
    seed: { type: 'string', default: '7' }, out: { type: 'string' }, units: { type: 'string', default: '20' },
    bearing: { type: 'string', default: '0' }, card: { type: 'string' }, mark: { type: 'string', default: '0.3' },
    rule: { type: 'string', default: 'coast' } } });
  const seed = Number(values.seed), body = drawBody(seed);
  const salt = { quiet: 1, taps: 2, observe: 3, push: 10 + Number(values.units) + Number(values.bearing), roll: 90 }[kind];
  if (!salt || !values.out) throw new Error('Usage: fake_day.mjs quiet|taps|observe|push|roll --seed N --out FILE');
  const ball = new FakeBall(body, seed * 100 + salt);
  let lines, answer = {};
  if (kind === 'quiet') lines = ball.listen({ seconds: 8 });
  else if (kind === 'taps') lines = ball.listen({ seconds: 11, knocks: knocksFor(seed).knocks });
  else if (kind === 'observe') lines = ball.run({ seconds: 3, session: { mode: 'observe' } }).lines;
  else {
    const run = kind === 'push'
      ? ball.pulse({ units: Number(values.units), bearing: Number(values.bearing), pulseSeconds: PUSH_SECONDS, seconds: 3 })
      : ball.run({ seconds: 5, session: { mode: 'controller' }, step: makeController({ rule: values.rule,
        card: JSON.parse(readFileSync(values.card, 'utf8')), mark: Number(values.mark) }) });
    lines = run.lines;
    answer = { tape_cm: Math.round(1000 * Math.hypot(...run.truth.position)) / 10 };
  }
  writeFileSync(values.out, jsonl(lines), { flag: 'wx' });
  console.log(JSON.stringify(answer));
}
