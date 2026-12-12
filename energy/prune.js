'use strict';

// Evaluate every declared cut on the current circuit. audit() must supply
// jointLeakedBits over the same readouts, resolution and trials for each cut.
function pruneUnits(circuit, audit, meetsTask) {
  let current = circuit;
  const before = audit(current);
  if (!meetsTask(before)) throw new Error('Unpruned circuit fails the task contract');

  let metrics = before;
  const rounds = [];
  while (true) {
    let best;
    const candidates = [];
    for (const unit of current.units.filter(unit => unit.prunable)) {
      const reduced = {...current, units: current.units.filter(other => other !== unit)};
      const measured = audit(reduced);
      const reason = !meetsTask(measured) ? 'task contract' :
        measured.jointLeakedBits > metrics.jointLeakedBits ? 'leakage increased' : null;
      candidates.push({cut: unit.id, reason, metrics: measured});
      if (reason === null && (!best || measured.jointLeakedBits < best.metrics.jointLeakedBits)) {
        best = {cut: unit.id, circuit: reduced, metrics: measured};
      }
    }

    rounds.push({candidates, accepted: best?.cut ?? null});
    if (!best) return {circuit: current, before, after: metrics, rounds};
    current = best.circuit;
    metrics = best.metrics;
  }
}

module.exports = {pruneUnits};
