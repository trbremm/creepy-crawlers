/** Frozen three-site reflex volume. The motor port reads three learned coordinates. */
const width = 24;
const graph = [[0, 1, 0], [0.5, 0, 0.5], [0, 1, 0]];
const sigmoid = x => 1 / (1 + Math.exp(-x));
const dot = (weights, values, bias) => weights.reduce((sum, weight, i) => sum + weight * values[i], bias);
const average = (row, sites) => sites[0].map((_, i) => row.reduce((sum, w, j) => sum + w * sites[j][i], 0));

export function makeLocalReflex(weights) {
  const wx = weights['cell.weight_ih'], wh = weights['cell.weight_hh'];
  const bx = weights['cell.bias_ih'], bh = weights['cell.bias_hh'];
  let state = Array.from({length: 3}, () => Array(width).fill(0));
  return (stimulus, relief) => {
    const ports = [[stimulus / 8, 0], [0, 0], [0, relief]];
    state = state.map((own, site) => {
      const row = graph[site];
      const input = [...own, ...average(row, state), ...ports[site], ...average(row, ports)];
      return own.map((old, i) => {
        const reset = sigmoid(dot(wx[i], input, bx[i]) + dot(wh[i], own, bh[i]));
        const update = sigmoid(dot(wx[width + i], input, bx[width + i]) + dot(wh[width + i], own, bh[width + i]));
        const at = 2 * width + i;
        const candidate = Math.tanh(dot(wx[at], input, bx[at]) + reset * dot(wh[at], own, bh[at]));
        return (1 - update) * candidate + update * old;
      });
    });
    let best = 0;
    for (let i = 1; i < 3; i++) if (state[1][i] > state[1][best]) best = i;
    return {action: best - 1, charge: 12 * state[0][3]};
  };
}

export function makeSchooledReflex(part) {
  let charge = 0, armed = 1, pending = 0, completion = 0;
  return (stimulus, relief, accepted) => {
    const active = Number(stimulus !== 0), returned = Number(relief !== 0);
    armed = part.arm[armed * 4 + active * 2 + returned];
    const {gain, bound, ingress, boundary} = part.charge;
    charge = Math.max(-bound, Math.min(bound, charge * gain[armed] + ingress * (stimulus + 8 * relief)));
    let potential = Math.abs(charge) >= boundary ? Math.sign(charge) : 0;
    if (part.completion) {
      [completion, potential] = part.completion[12 * completion + 6 * active + 3 * Number(accepted) + potential + 1];
    }
    let action;
    [pending, action] = part.pending[6 * pending + 3 * returned + potential + 1];
    return {action, charge};
  };
}

export function simulateLocalReflex(step, fixture, {ticks = 96, acceptance = true} = {}) {
  const rows = [];
  const offsets = {silence: [], clear: [0], blocked: [0], two: [0, 45],
                   compact: [0, 1, 2, 3], spaced: [0, 12, 24, 36]}[fixture.kind];
  const pulses = new Set(offsets.map(offset => fixture.start + offset));
  for (let tick = 0; tick < ticks; tick++) {
    const stimulus = pulses.has(tick) ? fixture.sign * fixture.strength : 0;
    const relief = tick >= fixture.delay ? -rows[tick - fixture.delay].realized : 0;
    const accepted = acceptance && tick > 0 && rows[tick - 1].realized !== 0;
    const {action, charge} = step(stimulus, relief, accepted);
    rows.push({stimulus, relief, action, charge, realized: tick >= fixture.blocked_until ? action : 0});
  }
  return rows;
}
