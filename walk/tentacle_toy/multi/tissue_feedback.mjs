/** Matched tissue layouts and motor-readout adapter for the spatial bench. */

const ORDERS = {4: [0, 1, 3, 2], 8: [0, 6, 1, 5, 3, 7, 2, 4]};

function random(seed) {
  let state = seed;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
}

function shuffle(items, rng) {
  const values = items.slice();
  for (let i = values.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [values[i], values[j]] = [values[j], values[i]];
  }
  return values;
}

export function connections(arms, levels, seed, layout) {
  const edges = [], order = ORDERS[arms], rng = random(seed);
  const even = Array.from({length: levels / 2}, (_, i) => 2 * i);
  const endpoints = order.map(() => layout === 'rewired' ? shuffle(even, rng) : even);
  for (let arm = 0; arm < arms; arm++) {
    for (let k = 0; k < levels - 1; k++) edges.push([arm * levels + k, arm * levels + k + 1, 1]);
  }
  for (let i = 0; i < arms; i++) {
    const a = order[i], b = order[(i + 1) % arms];
    if (layout === 'continuous') {
      for (let k = 0; k < levels; k++) edges.push([a * levels + k, b * levels + k, 0.6]);
    } else {
      for (const [k, j] of endpoints[a].entries()) edges.push([a * levels + j, b * levels + endpoints[b][k], 0.6]);
      for (let k = 1; k < levels; k += 4) {
        for (const arm of [a, b]) edges.push([arm * levels + k, arm * levels + k + 2, 0.6]);
      }
    }
  }
  return edges;
}

export function makeTissue(arms, levels, seed, layout) {
  const n = arms * levels;
  const graph = Array.from({length: n}, () => new Map());
  if (layout === 'local') {
    graph.forEach((row, i) => row.set(i, 1));
  } else {
    for (const [a, b, weight] of connections(arms, levels, seed, layout)) {
      graph[a].set(b, (graph[a].get(b) ?? 0) + weight);
      graph[b].set(a, (graph[b].get(a) ?? 0) + weight);
    }
  }
  const weights = graph.map(row => {
    const degree = [...row.values()].reduce((a, b) => a + b, 0);
    return [...row].sort(([a], [b]) => a - b).map(([i, value]) => [i, value / degree]);
  });
  let activity = new Float64Array(n), adaptation = new Float64Array(n);
  return {
    step(frames) {
      const field = frames.flat();
      const next = Float64Array.from(activity, (value, site) => {
        const [self, other, object, world, bend, motor] = field[site];
        const pressure = self + other + object + world;
        const drive = 0.65 * pressure / (4 + pressure) + 0.14 * Math.tanh(bend / 0.4) + 0.10 * motor;
        const incoming = weights[site].reduce((sum, [i, weight]) => sum + activity[i] * weight, 0);
        return 0.4 * value + 0.6 * Math.tanh(1.08 * incoming - adaptation[site] + drive);
      });
      adaptation = Float64Array.from(adaptation, (value, site) => 0.86 * value + 0.07 * activity[site]);
      activity = next;
      return activity;
    },
  };
}

export function makeFeedback(Spatial, arms, levels, seed, layout) {
  const tissue = layout === 'buffered' ? null : makeTissue(arms, levels, seed, layout);
  const gains = Array.from({length: arms}, () => new Float64Array(levels).fill(1));
  const stats = () => ({acts: 0, accepted: 0, relief: 0, noContact: 0});
  let counters = stats();
  return {
    spatial: {
      ...Spatial,
      driveDepth(sim, arm, tip, target, load, signedLoad) {
        Spatial.driveDepth(sim, arm, tip, target, load, signedLoad, {
          gains: gains[arm.i],
          observe(result, physicalLoad) {
            counters.acts += Number(!!result.action);
            counters.accepted += Number(result.accepted);
            counters.relief += Number(result.relieved);
            counters.noContact += Number(!!result.action && physicalLoad <= 0);
          },
        });
      },
    },
    observe(frame) {
      const force = [0, 0, 0];
      for (const site of frame.flat()) for (let k = 0; k < force.length; k++) force[k] += site[k];
      const used = gains.flatMap(arm => [...arm]);
      const row = {...counters, force, minGain: Math.min(...used), maxGain: Math.max(...used)};
      counters = stats();
      if (tissue) {
        const activity = tissue.step(frame);
        for (const [a, values] of gains.entries()) {
          for (let k = 0; k < levels; k++) values[k] = 1 + 0.5 * Math.tanh(activity[a * levels + k]);
        }
      }
      return row;
    },
  };
}
