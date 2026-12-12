// Load ../decide/brain.js and beat_counter_data.js first. Each call owns its state.
globalThis.beatCounter = function beatCounter() {
  const t = globalThis.beatTape;
  const counter = new globalThis.DecideBrain.Counter(t, 0, t.FULL);
  return {
    level: () => counter.level(),
    tick(heard) {
      counter.tick(Boolean(heard));
      return counter.level();
    }
  };
};
