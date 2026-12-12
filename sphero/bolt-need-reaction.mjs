/**
 * Reference reaction for the shortfall port. Create one per run.
 * Update every 20 ms with normalized evidence, normalized roaming need,
 * and a fresh flag from the evidence producer. Repeats hold the last urge.
 */
export function createNeedReaction() {
  let urgeToChange = 0;
  return ({ evidence, fresh, need }) => {
    if (fresh) {
      const threshold = 1 - need / 2;
      urgeToChange = Math.min(1, Math.max(0, 2 * (evidence - threshold)));
    }
    return { urgeToChange };
  };
}
