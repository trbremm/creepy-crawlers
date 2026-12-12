/** Replay one sampled CloudStrip from its frozen step matrices. */
function fields(model, a, b, layout) {
  const values = layout === 'paired' ? [(a - b) / 2, (a - b) / 2] : [a, -b];
  return model.write_left.map((row, i) => row[0] * values[0] + model.write_right[i][0] * values[1]);
}

function arrow(model, a, b, layout, late, settle) {
  let state = model.base.map(() => 0);
  function hold(a, b) {
    const input = fields(model, a, b, layout);
    for (let tick = 0; tick < settle; tick++) {
      state = model.weights.map((row, i) => {
        if (model.field[i]) return input[i];
        let drive = model.base[i] + model.self_gain[i] * state[i];
        for (let j = 0; j < row.length; j++) drive += row[j] * state[j];
        return (1 - model.alpha) * state[i] + model.alpha * Math.tanh(drive);
      });
    }
  }
  if (late) {
    const prior = late === 'mirror' ? -0.75 : 0.75;
    hold(prior, -prior);
  }
  hold(a, b);
  return model.read.reduce((total, coefficient, i) => total + coefficient * state[i], 0);
}

export function compare(model, a, b, {layout = 'paired', banded = false, late = false, settle = 12} = {}) {
  const positive = arrow(model, a, b, layout, late, settle);
  const negative = arrow(model, -a, -b, layout, late ? 'mirror' : false, settle);
  const {gain, band} = model.calibration[layout];
  const score = gain * (positive - negative) / 2;
  const order = Math.abs(score) <= (banded ? band : 0) ? 0 : Math.sign(score);
  return {score, greater: order > 0, equal: order === 0, order};
}

export function sortingPhase(items, phase, greater) {
  const out = items.slice();
  for (let left = phase % 2; left + 1 < out.length; left += 2) {
    if (greater(out[left].key, out[left + 1].key)) {
      [out[left], out[left + 1]] = [out[left + 1], out[left]];
    }
  }
  return out;
}
