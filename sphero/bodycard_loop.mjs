/** Which of the twin's guesses does the first loop rest on, and do the ball's own pushes replace them?
 *
 *   node sphero/bodycard_loop.mjs [--bodies 40] [--out results.json] [--keep DIR]
 *
 * For each never-seen body (sphero/fake_ball.mjs): six pushes and two listening
 * recordings are written in hardware.py's format, sphero/bodycard.py fits a card
 * without seeing the body, then two hand rules (sphero/roll-to-mark.mjs) roll to
 * a mark with the twin's guess, the card, the card plus a tape measure, and the
 * true numbers. Log 2026-12-13 21:47 holds the predictions.
 */
import { mkdtempSync, writeFileSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import { parseArgs } from 'node:util';
import { FakeBall, drawBody, GUESS } from './fake_ball.mjs';
import { record, truth } from './fake_day.mjs';
import { makeController, TWIN_GUESS } from './roll-to-mark.mjs';

const { values } = parseArgs({ options: { bodies: { type: 'string', default: '40' }, out: { type: 'string' },
  keep: { type: 'string' }, first: { type: 'string', default: '1000' } } });
const N = Number(values.bodies), FIRST = Number(values.first);
const root = values.keep ?? mkdtempSync(join(tmpdir(), 'bodycard-'));
const MARKS = [0.15, 0.25, 0.35], RULES = ['coast', 'feedback'], ARMS = ['guess', 'card', 'card+tape', 'true'];

function fit(dir, files, tape) {
  const out = join(dir, `card-${Date.now()}-${Math.random().toString(36).slice(2)}.json`);
  try {
    execFileSync('python', ['sphero/bodycard.py', 'fit', ...files, '--quiet', join(dir, 'quiet.jsonl'),
      '--taps', join(dir, 'taps.jsonl'), '--tape-cm', ...tape.map(c => c.toFixed(1)), '--out', out], { stdio: 'pipe' });
  } catch (error) { /* a card with only warnings exits 1 */ }
  return JSON.parse(readFileSync(out, 'utf8'));
}

function roll(body, seed, rule, card, mark) {
  const { truth: end } = new FakeBall(body, seed).run({ seconds: 5, step: makeController({ rule, card, mark }) });
  const along = Math.hypot(...end.position);
  return { miss: 100 * (along - mark), aim: 100 * Math.abs(end.position[1]), rest: end.speed < 0.01 };
}

const median = a => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : null; };
const bodies = [], tally = {};
for (const rule of RULES) for (const arm of ARMS) tally[`${rule}/${arm}`] = { arrived: 0, trials: 0, miss: [], short: 0, long: 0 };
for (let i = 0; i < N; i++) {
  const seed = FIRST + i, body = drawBody(seed), dir = join(root, `body-${seed}`);
  const rec = record(body, seed, dir), card = fit(dir, rec.files, rec.tape), t = truth(body);
  const usable = 'units_per_mps' in card;
  const arms = { guess: TWIN_GUESS, card: usable ? { ...card, ruler: null } : null, 'card+tape': usable ? card : null, true: t };
  const row = { seed, body, truth: t, knock: rec.knock, usable, warnings: card.warnings, rolls: [], card: usable ? Object.fromEntries(
    ['units_per_mps', 'units_offset', 'floor_units', 'floor_bracket', 'loop_delay_s', 'lag_s', 'stop_lag_s', 'ruler', 'noise_g',
      'self_gain', 'self_gain_r2', 'nose_axis', 'push_peak_g', 'knock_peak_g', 'push_over_knock', 'push_over_noise',
      'quiet_after_stop_s', 'knocks_found'].map(k => [k, card[k]])) : null };
  for (const rule of RULES) for (const arm of ARMS) for (const mark of MARKS) {
    const cell = tally[`${rule}/${arm}`];
    cell.trials++;
    if (!arms[arm]) continue;
    const r = roll(body, seed + 77 + Math.round(mark * 100), rule, arms[arm], mark);
    row.rolls.push({ rule, arm, mark, ...r });
    cell.miss.push(Math.abs(r.miss));
    if (Math.abs(r.miss) <= 2 && r.rest) cell.arrived++;
    else if (r.miss < 0) cell.short++; else cell.long++;
  }
  bodies.push(row);
}

// How well the card found each hidden number.
const ok = bodies.filter(b => b.usable);
const within = (name, test) => [name, ok.filter(test).length];
const rel = (a, b) => Math.abs(a / b - 1);
const fitScore = Object.fromEntries([
  within('units for 0.15 m/s within 15%', b => rel(b.card.units_per_mps * 0.15 + b.card.units_offset, b.truth.units_per_mps * 0.15) < 0.15),
  within('floor within its bracket', b => b.card.floor_bracket[0] < b.truth.floor_units + 1 && b.truth.floor_units <= b.card.floor_bracket[1]),
  within('loop delay within 30 ms', b => Math.abs(b.card.loop_delay_s - b.truth.loop_delay_s) <= 0.03),
  within('lag within 15% or 20 ms', b => rel(b.card.lag_s, b.truth.lag_s) < 0.15 || Math.abs(b.card.lag_s - b.truth.lag_s) < 0.02),
  within('stop lag within 15% or 20 ms', b => rel(b.card.stop_lag_s, b.truth.stop_lag_s) < 0.15 || Math.abs(b.card.stop_lag_s - b.truth.stop_lag_s) < 0.02),
  within('ruler within 3% (tape)', b => b.card.ruler != null && rel(b.card.ruler, b.truth.ruler) < 0.03),
  within('nose axis', b => b.card.nose_axis === b.truth.nose_axis),
  within('self gain sign', b => b.card.nose_axis === b.truth.nose_axis && Math.sign(b.card.self_gain) === Math.sign(b.truth.self_gain)),
  within('self gain within 25%', b => b.card.nose_axis === b.truth.nose_axis && rel(b.card.self_gain, b.truth.self_gain) < 0.25),
  within('noise within 25%', b => rel(b.card.noise_g, b.truth.noise_g) < 0.25),
  within('at least 4 of 5 knocks found', b => b.card.knocks_found >= 4 && b.card.knocks_found <= 5),
]);

// One number wrong at a time, twin's guess in the controller.
const sweep = [];
const moves = { unitsPerMps: [90, 320], floor: [8, 16], delay: [0.05, 0.33], tau: [0.08, 0.45], ruler: [0.88, 1.12], jitter: [0.002, 0.012] };
for (const [key, ends] of Object.entries(moves)) for (const value of ends) {
  const body = { ...GUESS };
  if (key === 'delay') { body.commandDelay = value * 0.55; body.sensorDelay = value * 0.45; } else body[key] = value;
  for (const rule of RULES) {
    const misses = [1, 2, 3].map(s => roll(body, 9000 + s, rule, TWIN_GUESS, 0.25));
    sweep.push({ key, value, rule, miss: median(misses.map(m => m.miss)), rest: misses.every(m => m.rest) });
  }
}
const base = RULES.map(rule => ({ rule, miss: roll({ ...GUESS }, 9001, rule, TWIN_GUESS, 0.25).miss }));

const summary = Object.fromEntries(Object.entries(tally).map(([k, c]) => [k, { arrived: c.arrived, trials: c.trials,
  median_abs_miss_cm: median(c.miss), worst_cm: c.miss.length ? Math.max(...c.miss) : null, short: c.short, long: c.long }]));
const ratio = ok.filter(b => b.card.push_over_knock != null).map(b => b.card.push_over_knock);
const result = { format: 1, bodies: N, first_seed: FIRST, usable_cards: ok.length, fit: fitScore, loop: summary, sweep_baseline: base, sweep,
  push_over_knock: { median: median(ratio), min: Math.min(...ratio), max: Math.max(...ratio) },
  quiet_after_stop_s: { median: median(ok.map(b => b.card.quiet_after_stop_s)), max: Math.max(...ok.map(b => b.card.quiet_after_stop_s)) },
  detail: bodies };
if (values.out) writeFileSync(values.out, JSON.stringify(result) + '\n', { flag: 'wx' });
const { detail, ...brief } = result;
console.log(JSON.stringify(brief, null, 1));
