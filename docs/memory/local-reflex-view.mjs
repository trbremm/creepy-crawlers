import { makeLocalReflex, makeSchooledReflex, simulateLocalReflex } from './local-reflex.mjs';

const $ = id => document.getElementById('trained-reflex-' + id);
const canvas = $('canvas');
const P = Pyro.kit(canvas.getContext('2d'));
const labels = {
  clear: 'Single request', blocked: 'Blocked, then open', two: 'Two requests',
  compact: 'Compact pulses', spaced: 'Spaced pulses', silence: 'Quiet',
};
const modes = {
  accepted: 'Schooled with acceptance', schooled: 'Schooled trace and retry',
  joint: 'Joint training pilot', disconnected: 'Acceptance disconnected',
};

function choose(select, options) {
  select.replaceChildren(...options.map(([value, name]) => new Option(name, value)));
}

function draw(fixture, actual, tick) {
  const x = t => 135 + t * 5.85;
  const rows = [
    {label: 'Stimulus', values: actual.map(r => r.stimulus / 8)},
    {label: 'Reference acts', values: Object.fromEntries(fixture.exact_realized)},
    {label: 'Selected acts', values: actual.map(r => r.realized)},
  ];
  P.ground(canvas.width, canvas.height);
  if (fixture.blocked_until) {
    P.wash(ctx => ctx.rect(x(0), 19, x(fixture.blocked_until) - x(0), 160), 'ash', 0.18);
    P.label('Actuator blocked', x(0) + 4, 33, {size: 12});
  }
  rows.forEach((row, i) => {
    const y = 55 + i * 57;
    P.label(row.label, 14, y + 3, {size: 15});
    P.seg(x(0), y, x(95), y, {a: 0.33, ends: false});
    for (let t = 0; t < 96; t++) {
      const n = row.values[t];
      if (!n) continue;
      P.seg(x(t), y, x(t), y - 19 * n, {w: 2.8, a: 0.85, seed: t});
    }
  });
  P.seg(x(tick), 38, x(tick), 178, {col: Pyro.tint('rust', 0.88), w: 1.7, ends: false});
  for (const t of [0, 20, 40, 60, 80, 95]) P.label(String(t), x(t), 199, {size: 13, align: 'center'});
  P.label('tick', 14, 199, {size: 13});
}

try {
  const response = await fetch('local-reflex-data.json');
  if (!response.ok) throw new Error(response.statusText);
  const data = await response.json();
  choose($('mode'), Object.entries(modes));
  choose($('fixture'), Object.entries(labels));
  choose($('seed'), data.accepted.map(row => [row.seed, `Seed ${row.seed}`]));
  $('mode').value = 'accepted';
  $('fixture').value = 'blocked';
  const ticks = $('tick');
  ticks.value = 42;

  let current;
  function show() {
    const tick = Number(ticks.value);
    const {fixture, rows} = current;
    draw(fixture, rows, tick);
    const actions = (values) => values.length ? values.map(([t, a]) => `${a > 0 ? '+' : '−'}${t}`).join(', ') : 'none';
    const observed = rows.flatMap((r, t) => r.realized ? [[t, r.realized]] : []);
    $('reading').textContent = `Tick ${tick} · trace ${rows[tick].charge.toFixed(2)} · relief ${rows[tick].relief} · reference acts ${actions(fixture.exact_realized)} · selected acts ${actions(observed)}`;
  }

  function run() {
    const mode = $('mode').value, seed = Number($('seed').value);
    const fixture = data.fixtures.find(row => row.kind === $('fixture').value);
    const family = mode === 'disconnected' ? 'accepted' : mode;
    const model = data[family].find(row => row.seed === seed);
    const step = mode === 'joint' ? makeLocalReflex(model.weights) : makeSchooledReflex(model.part);
    current = {fixture, rows: simulateLocalReflex(step, fixture, {acceptance: mode !== 'disconnected'})};
    show();
  }

  for (const id of ['mode', 'fixture', 'seed']) $(id).addEventListener('change', run);
  ticks.addEventListener('input', show);
  run();
} catch (error) {
  $('reading').textContent = 'The reflex replay could not load.';
  console.error(error);
}
