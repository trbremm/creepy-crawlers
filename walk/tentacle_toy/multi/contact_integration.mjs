/** Experimental directional sensor front ends for the frozen tentacle reflex. */
const DEAD = 2;  // 0.5 in the existing reflex's stimulus units
const RETENTION = 0.75;
const MAX_GAP = 6;

export function makeContactIntegrator(mode) {
  let charge = 0, previousDirection = 0, confirmedAt = -Infinity, reference = 0;
  return (touch, effort, tick) => {
    let evidence = touch;
    let bridged = false, released = false;
    if (mode === 'confirmed' || mode === 'release') {
      if (Math.abs(touch) >= DEAD) {
        previousDirection = Math.sign(touch);
        confirmedAt = tick;
        reference = Math.abs(effort);
        if (previousDirection * effort >= DEAD) evidence = (touch + effort) / 2;
      } else {
        const protectedGap = tick - confirmedAt <= MAX_GAP;
        const loadHeld = previousDirection * effort >= Math.max(DEAD, 0.5 * reference);
        if (protectedGap && loadHeld) {
          evidence = effort;
          bridged = true;
        } else if (mode === 'release' && protectedGap && !loadHeld) {
          charge = 0;
          confirmedAt = -Infinity;
          released = true;
        }
      }
    }
    evidence = Math.max(-32, Math.min(32, evidence));
    charge = mode === 'raw' ? evidence : RETENTION * charge + (1 - RETENTION) * evidence;
    return { signed: Math.abs(charge) < DEAD ? 0 : charge, charge, bridged, released };
  };
}

export function contactHandoff(previous, current, tick, overlappingOnly = false) {
  return current.map((touch, joint) => {
    if (Math.abs(touch) < DEAD || Math.abs(previous[joint].touch) >= DEAD) return 0;
    const neighbouring = [joint - 1, joint + 1].filter(index => previous[index]);
    const eligible = neighbouring.filter(index => {
      const neighbour = previous[index];
      const overlap = Math.sign(touch) * current[index] >= DEAD;
      return (!overlappingOnly || overlap) && tick - neighbour.lastTouch <= 1 &&
        neighbour.charge * touch > 0;
    });
    return 0.5 * Math.sign(touch) * Math.max(0, ...eligible.map(index => Math.abs(previous[index].charge)));
  });
}
