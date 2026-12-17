const root = document.querySelector('#loaded-patch');
const control = id => root.querySelector(`#loaded-patch-${id}`);
const choice = control('pair');
const tick = control('tick');
const sample = control('sample');
const canvas = control('plot');
const ctx = canvas.getContext('2d');
const pyro = Pyro.kit(ctx);
const format = value => value.toFixed(4);
const placements = ['loaded', 'quiet'];

async function load(path) {
  const response = await fetch(new URL(path, import.meta.url));
  if (!response.ok) throw new Error(`HTTP ${response.status} for ${path}`);
  if (!path.endsWith('.gz')) return response.json();
  // Pages serves the archive as a file. Some servers may decode gzip in transit.
  const bytes = new Uint8Array(await response.arrayBuffer());
  if (bytes[0] !== 0x1f || bytes[1] !== 0x8b) return JSON.parse(new TextDecoder().decode(bytes));
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Response(stream).json();
}

function delta(a, b) {
  return Math.max(...a.map((value, i) => Math.abs(value - b[i])));
}

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(history, loaded, quiet, scales) {
  repaintDraw = () => draw(history, loaded, quiet, scales);
  const left = 64;
  const right = 612;
  pyro.ground(canvas.width, canvas.height);
  ctx.font = '17px system-ui';
  ctx.fillStyle = Pyro.ink();
  const plots = [
    {label: 'Applied history · demand per sample', top: 31, min: 0, max: 1, series: [history]},
    {label: 'Touch field · root to tip', top: 126, min: -scales.field, max: scales.field, series: [loaded.field, quiet.field]},
    {label: 'Bend command · root to tip', top: 221, min: -scales.bend, max: scales.bend, series: [loaded.bend, quiet.bend]},
  ];
  for (const {label, top, min, max, series} of plots) {
    const height = 66;
    const y = value => top + height * (max - value) / (max - min);
    ctx.fillStyle = Pyro.ink();
    ctx.fillText(label, left, top - 8);
    ctx.fillText(max.toFixed(1), 8, top + 6);
    ctx.fillText(min.toFixed(1), 8, top + height);
    pyro.seg(left, y(0), right, y(0), {a: 0.35, wob: 0, ends: false});
    series.forEach((values, i) => {
      ctx.setLineDash(i ? [6, 5] : []);
      pyro.line(values.map((value, j) => [left + (right - left) * j / (values.length - 1), y(value)]),
        {col: i ? Pyro.ink(0.9) : Pyro.tint('rust', 1), w: 2.4, wob: 0, ends: false});
    });
    ctx.setLineDash([]);
  }
}

try {
  const [grips, histories] = await Promise.all([
    load('../energy/results/bolt_loaded_patch.json.gz'),
    load('./loaded-patch-histories.json'),
  ]);
  const cases = grips.flatMap(grip => grip.pairs.map(pair => {
    const differences = pair.loaded.trace.map((frame, i) => delta(frame.bend, pair.quiet.trace[i].bend));
    const laterPeak = differences.indexOf(Math.max(...differences.slice(1)), 1);
    return {grip, pair, differences, laterPeak};
  }));
  const scales = {field: 1, bend: 1};
  for (const {pair} of cases) {
    for (const placement of placements) {
      for (const frame of pair[placement].trace) {
        for (const key of Object.keys(scales)) {
          scales[key] = Math.max(scales[key], ...frame[key].map(Math.abs));
        }
      }
    }
  }
  for (const key of Object.keys(scales)) scales[key] = Math.ceil(10 * scales[key]) / 10;

  cases.forEach(({grip, pair}, i) => choice.add(new Option(`Checkpoint ${grip.seed} · ${pair.history}`, i)));

  function render() {
    const {pair, differences, laterPeak} = cases[Number(choice.value)];
    const i = Number(tick.value);
    const loaded = pair.loaded.trace[i];
    const quiet = pair.quiet.trace[i];
    const time = i === 0 ? 'First free touch' : `Free tick ${loaded.tick} (${(loaded.tick * 0.02).toFixed(2)} s after release)`;
    sample.textContent = `${time}. Largest difference across segments is ${format(delta(loaded.field, quiet.field))} in touch and ${format(differences[i])} in bend. The later bend difference peaks at ${format(differences[laterPeak])} on tick ${laterPeak}.`;
    draw(histories[pair.history], loaded, quiet, scales);
  }

  function selectPair() {
    const {grip, pair} = cases[Number(choice.value)];
    control('demand').textContent =
      `First free demand in tap units was ${format(grip.demand[grip.loaded])} at loaded patch ${grip.loaded} and zero at quiet patch ${grip.quiet}.`;
    const outcomes = control('outcomes');
    outcomes.replaceChildren();
    for (const placement of placements) {
      const {grant, outcome} = pair[placement];
      const row = outcomes.insertRow();
      const header = document.createElement('th');
      header.scope = 'row';
      header.textContent = placement === 'loaded' ? `Loaded patch ${grip.loaded}` : `Quiet patch ${grip.quiet}`;
      row.append(header);
      row.insertCell().textContent = format(grant[grip.loaded]);
      row.insertCell().textContent = format(grant[grip.quiet]);
      row.insertCell().textContent = `${outcome.held ? 'Held' : 'Lost hold'} · ${outcome.touching_end ? 'in contact' : 'contact ended'}`;
    }
    tick.max = String(pair.loaded.trace.length - 1);
    tick.value = '0';
    render();
  }

  choice.addEventListener('change', selectPair);
  tick.addEventListener('input', render);
  control('first').addEventListener('click', () => {
    tick.value = '0';
    render();
  });
  control('peak').addEventListener('click', () => {
    tick.value = String(cases[Number(choice.value)].laterPeak);
    render();
  });
  selectPair();
  control('controls').disabled = false;
} catch (error) {
  sample.textContent = 'The loaded-patch recordings could not load. The archive is linked below.';
  console.error(error);
}
