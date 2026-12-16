import model from './lamina-weights.mjs';

// Each state represents six identical columns. Incoming links have been
// summed across the ring before the nonlinear update.
function column() {
  const { alpha, selfGain, bias, gain, links, readout, offset } = model;
  let state = new Float64Array(bias.length), next = state.slice();
  return x => {
    let output = offset;
    for (let i = 0; i < state.length; i++) {
      let field = selfGain * state[i] + bias[i] + gain[i] * x;
      for (let j = 0; j < state.length; j++) field += links[i][j] * state[j];
      next[i] = state[i] + alpha * (Math.tanh(field) - state[i]);
      output += readout[i] * next[i];
    }
    [state, next] = [next, state];
    return output;
  };
}

export function scentEye(initial) {
  const direct = column(), complement = column();
  function read(scent) {
    const x = .2 + .6 * scent;
    return (direct(x) - complement(1 - x)) / 2;
  }
  for (let i = 0; i < 20; i++) read(initial);
  return read;
}

export function checkEye(reference) {
  const read = scentEye(reference.input[0]);
  return reference.input.every((x, i) => Math.abs(read(x) - reference.output[i]) < 1e-5);
}
