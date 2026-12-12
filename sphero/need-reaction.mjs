// Reference urge at the 20 ms consumer port. A fresh encoder-derived cue
// steps the processor. A new need can affect the urge on every tick.
export function createNeedReaction(processEvidence = evidence => evidence) {
  let sampledEvidence = 0;
  return ({ evidence, fresh }, need) => {
    if (!Number.isFinite(need) || need < 0 || need > 1) {
      throw new RangeError('Roaming need must be in [0, 1]');
    }
    if (typeof fresh !== 'boolean') {
      throw new TypeError('Cue freshness must be boolean');
    }
    if (fresh) {
      if (!Number.isFinite(evidence) || evidence < 0 || evidence > 1) {
        throw new RangeError('Fresh shortfall evidence must be in [0, 1]');
      }
      sampledEvidence = processEvidence(evidence);
    }
    return need * sampledEvidence;
  };
}
