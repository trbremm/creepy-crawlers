import { checkpoints } from './checkpoints.mjs';

const TURN = 2 * Math.PI;

function rowAt(coefficients, basis) {
  return coefficients[0].map((_, column) =>
    basis.reduce((sum, term, mode) => sum + term * coefficients[mode][column], 0));
}

export function freezeCell({ incoming, outgoing }, count) {
  const sites = [];
  for (let point = 0; point < count; point++) {
    const theta = TURN * point / count;
    const modes = Array.from({ length: (incoming[0].length - 1) / 2 }, (_, i) => (i + 1) * theta);
    const basis = [1, ...modes.map(Math.cos), ...modes.map(Math.sin)];
    for (let ring = 0; ring < incoming.length; ring++) {
      sites.push({ input: rowAt(incoming[ring], basis), dipole: rowAt(outgoing[ring], basis) });
    }
  }
  return (...cue) => {
    const arrows = Array(outgoing[0][0].length).fill(0);
    for (const { input, dipole } of sites) {
      const field = cue.reduce((sum, value, i) => sum + value * input[i], input.at(-1));
      const activity = Math.tanh(field) / sites.length;
      for (let i = 0; i < arrows.length; i++) arrows[i] += activity * dipole[i];
    }
    return arrows;
  };
}

export function frozenBoard(seed = 1, density = 16) {
  return Object.fromEntries(Object.entries(checkpoints[seed - 1]).map(([port, cell]) =>
    [port, freezeCell(cell, density)]));
}
