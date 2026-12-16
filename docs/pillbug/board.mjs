import { checkpoints } from './checkpoints.mjs';

const TURN = 2 * Math.PI;

function rowAt(coefficients, basis) {
  return coefficients[0].map((_, column) =>
    basis.reduce((sum, term, mode) => sum + term * coefficients[mode][column], 0));
}

export function freezeCell({ incoming, outgoing }, count, material) {
  const sites = [];
  for (let point = 0; point < count; point++) {
    const theta = TURN * point / count;
    const modes = Array.from({ length: (incoming[0].length - 1) / 2 }, (_, i) => (i + 1) * theta);
    const basis = [1, ...modes.map(Math.cos), ...modes.map(Math.sin)];
    for (let ring = 0; ring < incoming.length; ring++) {
      sites.push({ input: rowAt(incoming[ring], basis), dipole: rowAt(outgoing[ring], basis) });
    }
  }
  // Keep the original site order for the dipole sum. Pack the two rings
  // separately for material contact, one angular grid per Fourier sheet.
  const h = material && new Float64Array(sites.length);
  const slots = material && incoming.map(() => ({
    r:Array(count).fill(.6), z:Array(count).fill(.5),
    th:Array.from({length:count},(_,i)=>TURN*i/count)
  }));
  return (...cue) => {
    const arrows = Array(outgoing[0][0].length).fill(0);
    const drive = material && material.volume(h,h,slots);
    for (let j=0; j<sites.length; j++) {
      const { input, dipole } = sites[j];
      const i = (j%incoming.length)*count + Math.floor(j/incoming.length);
      const field = cue.reduce((sum, value, i) => sum + value * input[i], input.at(-1));
      const value = Math.tanh(field + (drive ? .1*drive[i] : 0));
      if (h) h[i] = value;
      const activity = value / sites.length;
      for (let i = 0; i < arrows.length; i++) arrows[i] += activity * dipole[i];
    }
    return arrows;
  };
}

export function frozenBoard(seed = 1, density = 16) {
  return Object.fromEntries(Object.entries(checkpoints[seed - 1]).map(([port, cell]) =>
    [port, freezeCell(cell, density)]));
}

export function toyBoard(seed, material) {
  const board = frozenBoard(seed);
  for (const port of ['shell','drive']) {
    board[port] = freezeCell(checkpoints[seed-1][port],16,material);
  }
  return board;
}
