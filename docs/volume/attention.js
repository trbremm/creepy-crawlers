// One observation per seven hops. No destination is passed to the phase controller.
function newAttention() {
  const counter = beatCounter();
  return {counter, phase:0, speed:1, samples:0, level:counter.level(), heard:false};
}

function respond(ctl, heard) {
  ctl.heard = heard;
  const integrated = ctl.counter.tick(heard);
  ctl.level = ctl.instant ? Number(heard) : integrated;
  ctl.speed = ctl.level < 0.03 ? 1 : 0;
  ctl.phase = (ctl.phase + ctl.speed * (ctl.stride ?? 1)) % 128;
  ctl.samples++;
}

function sampleLeaf(state, ctl) {
  const past = state.arrivals.slice();
  // Hold a single carrier pair for a complete traversal. Advance the shared
  // carrier by 16 cycles per 128 observations, independently of the beat.
  for (let hop=0; hop<7; hop++)
    TreeCore.advance(state, 0, 0, ctl.phase, false, false, ctl.samples);
  state.arrivals = [state.active, ...past.slice(0,17)];
  return state.active.length === 1 ? state.active[0] : -1;
}

function listen(state, ctl, target) {
  const leaf = sampleLeaf(state, ctl);
  respond(ctl, leaf >= 0 && leaf === target);
}
