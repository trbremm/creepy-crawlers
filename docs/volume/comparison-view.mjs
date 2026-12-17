import { compare, sortingPhase } from './comparison.mjs';

const $ = id => document.getElementById(id);
const canvas = $('sort-canvas');
const P = Pyro.kit(canvas.getContext('2d'));
const original = [0.5, 0, 0.5, -0.75, 0, 0.25, -0.25, -1].map((key, id) => ({key, id}));
let tiles = original, phase = 0;
const display = order => order === 0 ? 'a = b' : order > 0 ? 'a > b' : 'a < b';

try {
  const {models, settle} = await fetch('comparison-data.json').then(response => {
    if (!response.ok) throw new Error(response.statusText);
    return response.json();
  });
  const selected = () => models.find(model => model.seed === Number($('seed').value));

  globalThis.addEventListener?.('davinci-redraw', () => showPair());
  function showPair() {
    const a = $('a').valueAsNumber, b = $('b').valueAsNumber;
    if (!Number.isFinite(a) || !Number.isFinite(b)) {
      $('pair-reading').textContent = 'Enter two finite values.';
      return;
    }
    const model = selected(), late = $('late').checked;
    const rows = [
      ['Exact', Math.sign(a - b)],
      ['Paired strict', compare(model, a, b, {settle, late}).order],
      ['Paired with band', compare(model, a, b, {settle, late, banded: true}).order],
      ['Split with band', compare(model, a, b, {settle, late, layout: 'split', banded: true}).order],
    ];
    $('pair-reading').replaceChildren(...rows.map(([name, order]) => {
      const row = document.createElement('div');
      row.textContent = `${name} · ${display(order)}`;
      return row;
    }));
  }

  globalThis.addEventListener?.('davinci-redraw', () => showChain());
  function showChain() {
    const x = i => 50 + 94 * i;
    P.ground(canvas.width, canvas.height);
    if (phase < tiles.length) {
      for (let i = phase % 2; i + 1 < tiles.length; i += 2) {
        P.curve([[x(i), 66], [x(i) + 47, 21], [x(i + 1), 66]], {seed: i, w: 1.65});
      }
    }
    tiles.forEach(({key, id}, i) => {
      P.plate(x(i) - 36, 67, 72, 76, {seed: id});
      P.label(String(key), x(i), 99, {align: 'center', size: 19, bold: true});
      P.label(`ID ${id + 1}`, x(i), 124, {align: 'center', size: 13});
    });
    $('pass').textContent = `Pass ${phase} of ${tiles.length}`;
    $('step').disabled = phase === tiles.length;
  }

  for (const id of ['a', 'b', 'late', 'seed']) $(id).addEventListener('input', showPair);
  $('step').addEventListener('click', () => {
    const model = selected();
    tiles = sortingPhase(tiles, phase++, (a, b) => compare(model, a, b, {settle}).greater);
    showChain();
  });
  $('reset').addEventListener('click', () => { tiles = original; phase = 0; showChain(); });
  $('reset').disabled = false;
  showPair();
  showChain();
} catch (error) {
  $('pair-reading').textContent = 'The comparison part could not load.';
  console.error(error);
}
